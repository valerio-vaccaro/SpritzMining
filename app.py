from flask import Flask, request, render_template, redirect, url_for, abort, flash, jsonify
import sqlite3
from datetime import datetime, timedelta
import uuid
import os
import json
import hashlib
import struct
import secrets

app = Flask(__name__)
app.secret_key = 'supersecretkey'

# Get domain from environment variable, default to production URL
DOMAIN = os.environ.get('SPRITZMINING_DOMAIN', 'https://mining.satoshispritz.it')
# Get Onion URL from environment variable, default to spritzmining.onion
ONION_URL = os.environ.get('ONION_URL', 'http://spritzmining.onion')

# List of emojis for participants (common emojis well-supported by browsers)
PARTICIPANT_EMOJIS = [
    '🎯', '🚀', '⭐', '🔥', '💎', '🎲', '🎪', '🎨', '🎭', '🎬',
    '🏆', '🥇', '🥈', '🥉', '🎖️', '🏅', '🎗️', '🎟️', '🎫', '🎴',
    '🃏', '🀄', '🎰', '🎮', '🕹️', '🎳', '🎱', '🏓', '🏸', '⚽',
    '🏀', '🏈', '⚾', '🎾', '🏐', '🏉', '🌍', '🌎', '🌏', '🌐',
    '🗺️', '🧭', '🏔️', '⛰️', '🌋', '🗻', '🏕️', '🏖️', '🏜️', '🏝️',
    '🏞️', '🏟️', '🏛️', '🏗️', '🏘️', '🏚️', '🏠', '🏡', '🏢', '🏣',
    '🏤', '🏥', '🏦', '🏨', '🏩', '🦄', '🐉', '🐲', '🦁', '🐯',
    '🐰', '🐻', '🐼', '🐨', '🐵', '🦊', '🐺', '🐗', '🐴', '🦓',
    '🦌', '🐮', '🐷', '🐽', '🐸', '🐊', '🐢', '🦎', '🐍', '🦕',
    '🦖', '🐳', '🐋', '🐬', '🐟', '🐠', '🐡', '🦈', '🐙', '🐚',
    '🐌', '🦋', '🐛', '🐜', '🐝', '🐞', '🦗', '🕷️', '🦂', '🦟',
    '💐', '🌸', '💮', '🏵️', '🌹', '🥀', '🌺', '🌻', '🌼', '🌷',
    '🌱', '🌲', '🌳', '🌴', '🌵', '🌶️', '🌾', '🌿', '☘️', '🍀',
    '🍁', '🍂', '🍃', '🍇', '🍈', '🍉', '🍊', '🍋', '🍌', '🍍',
    '🥭', '🍎', '🍏', '🍐', '🍑', '🍒', '🍓', '🥝', '🍅', '🥥',
    '🥑', '🍆', '🥔', '🥕', '🌽', '🥒', '🥬', '🥦', '🥗', '🥘',
    '🥙', '🥚', '🥛', '🥜', '🥞', '🥟', '🥠', '🥡', '🥢', '🥣',
    '🥤', '🥧', '🥨', '🥩', '🥪', '🥫', '🥮', '🥯', '🥰', '🥱',
    '🥲', '🥳', '🥴', '🥵', '🥶', '🥷', '🥸', '🥹', '🥺', '🦀',
    '🦂', '🦃', '🦄', '🦅', '🦆', '🦇', '🦈', '🦉', '🦊', '🦋',
    '🦌', '🦍', '🦎', '🦏', '🦐', '🦑', '🦒', '🦓', '🦔', '🦕',
    '🦖', '🦗', '🦘', '🦙', '🦚', '🦛', '🦜', '🦝', '🦞', '🦟',
    '🦡', '🦢', '🧀', '🧁', '🧂', '🧃', '🧄', '🧅', '🧆', '🧇',
    '🧈', '🧉', '🧊', '🧋', '🧍', '🧎', '🧏', '🧐', '🧑', '🧒',
    '🧓', '🧔', '🧕', '🧖', '🧗', '🧘', '🧙', '🧚', '🧛', '🧜',
    '🧝', '🧞', '🧟', '🧠', '🧡', '🧢', '🧣', '🧤', '🧥', '🧦',
    '🧧', '🧨', '🧩', '🧪', '🧫', '🧬', '🧭', '🧮', '🧯', '🧰',
    '🧱', '🧲', '🧳', '🧴', '🧵', '🧶', '🧷', '🧸', '🧹', '🧺',
    '🧻', '🧼', '🧽', '🧾', '🧿', '🩰', '🩱', '🩲', '🩳', '🩴',
    '🩵', '🩶', '🩷', '🩸', '🩹', '🩺', '🪀', '🪁', '🪂', '🪃',
    '🪄', '🪅', '🪆', '🪇', '🪈', '🪉', '🪊', '🪋', '🪌', '🪍',
    '🪎', '🪏', '🪐', '🪑', '🪒', '🪓', '🪔', '🪕', '🪖', '🪗',
    '🪘', '🪙', '🪚', '🪛', '🪜', '🪝', '🪞', '🪟', '🪠', '🪡',
    '🪢', '🪣', '🪤', '🪥', '🪦', '🪧', '🪨', '🪩', '🪪', '🪫',
    '🪬', '🪭', '🪮', '🪯', '🪰', '🪱', '🪲', '🪳', '🪴', '🪵',
    '🪶', '🪷', '🪸', '🪹', '🪺', '🪻', '🪼', '🪽', '🪾', '🪿',
    '🫀', '🫁', '🫂', '🫃', '🫄', '🫅', '🫆', '🫇', '🫈', '🫉',
    '🫊', '🫋', '🫌', '🫍', '🫎', '🫏', '🫐', '🫑', '🫒', '🫓',
    '🫔', '🫕', '🫖', '🫗', '🫘', '🫙', '🫚', '🫛', '🫜', '🫝',
    '🫞', '🫟', '🫠', '🫡', '🫢', '🫣', '🫤', '🫥', '🫦', '🫧',
    '🫨', '🫩', '🫪', '🫫', '🫬', '🫭', '🫮', '🫯', '🫰', '🫱',
    '🫲', '🫳', '🫴', '🫵', '🫶', '🫷', '🫸', '🫹', '🫺', '🫻',
    '🫼', '🫽', '🫾', '🫿'
]

def get_participant_emoji(name):
    """Get a consistent emoji for a participant based on their name."""
    if not name:
        return '👤'
    hash_value = hash(name)
    emoji_index = abs(hash_value) % len(PARTICIPANT_EMOJIS)
    return PARTICIPANT_EMOJIS[emoji_index]

app.jinja_env.globals['get_participant_emoji'] = get_participant_emoji

def format_nonce_hex(nonce_value):
    """Format nonce value as hex with 0x prefix"""
    if nonce_value is None:
        return 'N/A'
    try:
        # Convert to int if it's a string
        if isinstance(nonce_value, str):
            # Try to parse as hex first
            if nonce_value.startswith('0x') or nonce_value.startswith('0X'):
                nonce_int = int(nonce_value, 16)
            elif all(c in '0123456789abcdefABCDEF' for c in nonce_value) and len(nonce_value) <= 8:
                nonce_int = int(nonce_value, 16)
            else:
                nonce_int = int(nonce_value, 10)
        else:
            nonce_int = int(nonce_value)
        return '0x' + format(nonce_int, '08X')
    except (ValueError, TypeError):
        return str(nonce_value)

app.jinja_env.globals['format_nonce_hex'] = format_nonce_hex

# Hash PIN function
def hash_pin(pin):
    """Hash a PIN using SHA256"""
    return hashlib.sha256(pin.encode()).hexdigest()

def verify_pin(pin, pin_hash):
    """Verify a PIN against its hash"""
    return hash_pin(pin) == pin_hash

def generate_random_header_values():
    """Generate random hex values for Previous Block Hash and Merkle Root"""
    random_prev_hash = secrets.token_hex(32)  # 32 bytes = 64 hex characters
    random_merkle_root = secrets.token_hex(32)  # 32 bytes = 64 hex characters
    return {'random_prev_hash': random_prev_hash, 'random_merkle_root': random_merkle_root}

def calculate_block_hash(version, prev_hash, merkle_root, timestamp, difficulty_bits, nonce):
    """
    Calculate Bitcoin block hash (double SHA256) from header components.
    
    Bitcoin block header structure (80 bytes):
    - Version (4 bytes, little-endian)
    - Previous block hash (32 bytes, little-endian)
    - Merkle root (32 bytes, little-endian)
    - Timestamp (4 bytes, little-endian)
    - Difficulty bits (4 bytes, little-endian)
    - Nonce (4 bytes, little-endian)
    """
    # Convert hex strings to bytes
    prev_hash_bytes = bytes.fromhex(prev_hash)
    merkle_root_bytes = bytes.fromhex(merkle_root)
    
    # Pack header components (all little-endian)
    header = struct.pack('<I', version)  # Version (4 bytes)
    header += prev_hash_bytes[::-1]  # Previous block hash (32 bytes, reversed for little-endian)
    header += merkle_root_bytes[::-1]  # Merkle root (32 bytes, reversed for little-endian)
    header += struct.pack('<I', timestamp)  # Timestamp (4 bytes)
    header += struct.pack('<I', difficulty_bits)  # Difficulty bits (4 bytes)
    header += struct.pack('<I', nonce)  # Nonce (4 bytes)
    
    # Double SHA256
    first_hash = hashlib.sha256(header).digest()
    block_hash = hashlib.sha256(first_hash).digest()
    
    # Return hash as hex string (big-endian for display)
    return block_hash[::-1].hex()

# DB init
def init_db():
    conn = sqlite3.connect('mining_games.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS games
                 (game_id TEXT PRIMARY KEY, title TEXT, status TEXT, created_at DATETIME, expires_at DATETIME,
                  game_pin_hash TEXT, stop_pin_hash TEXT,
                  version INTEGER, prev_hash TEXT, merkle_root TEXT, timestamp INTEGER, difficulty_bits INTEGER)''')
    # Add PIN columns if they don't exist (for existing databases)
    try:
        c.execute('ALTER TABLE games ADD COLUMN game_pin_hash TEXT')
    except sqlite3.OperationalError:
        pass
    try:
        c.execute('ALTER TABLE games ADD COLUMN stop_pin_hash TEXT')
    except sqlite3.OperationalError:
        pass
    # Add header fields if they don't exist
    try:
        c.execute('ALTER TABLE games ADD COLUMN version INTEGER')
    except sqlite3.OperationalError:
        pass
    try:
        c.execute('ALTER TABLE games ADD COLUMN prev_hash TEXT')
    except sqlite3.OperationalError:
        pass
    try:
        c.execute('ALTER TABLE games ADD COLUMN merkle_root TEXT')
    except sqlite3.OperationalError:
        pass
    try:
        c.execute('ALTER TABLE games ADD COLUMN timestamp INTEGER')
    except sqlite3.OperationalError:
        pass
    try:
        c.execute('ALTER TABLE games ADD COLUMN difficulty_bits INTEGER')
    except sqlite3.OperationalError:
        pass
    
    c.execute('''CREATE TABLE IF NOT EXISTS nonces
                 (nonce_id INTEGER PRIMARY KEY AUTOINCREMENT, game_id TEXT, username TEXT,
                  nonce_value INTEGER, hash_value TEXT, timestamp DATETIME, header_timestamp INTEGER,
                  start_time DATETIME, end_time DATETIME, time_spent REAL,
                  FOREIGN KEY (game_id) REFERENCES games(game_id))''')
    # Add header_timestamp column if it doesn't exist (for existing databases)
    try:
        c.execute('ALTER TABLE nonces ADD COLUMN header_timestamp INTEGER')
    except sqlite3.OperationalError:
        pass  # Column already exists
    # Add start_time and end_time columns if they don't exist
    try:
        c.execute('ALTER TABLE nonces ADD COLUMN start_time DATETIME')
    except sqlite3.OperationalError:
        pass  # Column already exists
    try:
        c.execute('ALTER TABLE nonces ADD COLUMN end_time DATETIME')
    except sqlite3.OperationalError:
        pass  # Column already exists
    # Add time_spent column if it doesn't exist
    try:
        c.execute('ALTER TABLE nonces ADD COLUMN time_spent REAL')
    except sqlite3.OperationalError:
        pass  # Column already exists
    
    conn.commit()
    conn.close()

init_db()

@app.route('/')
def index():
    conn = sqlite3.connect('mining_games.db')
    c = conn.cursor()
    # Get games with participant count
    c.execute('''SELECT g.game_id, g.title, g.status, g.created_at, g.expires_at,
                        COUNT(DISTINCT n.username) as participant_count
                 FROM games g
                 LEFT JOIN nonces n ON g.game_id = n.game_id
                 GROUP BY g.game_id, g.title, g.status, g.created_at, g.expires_at
                 ORDER BY g.created_at DESC''')
    games_raw = c.fetchall()
    
    # Process games to add expiration status
    games = []
    now = datetime.now()
    for game in games_raw:
        game_id, title, status, created_at, expires_at, participant_count = game
        is_expired = False
        if expires_at:
            expires_dt = datetime.strptime(expires_at, "%Y-%m-%d %H:%M:%S")
            if now > expires_dt:
                is_expired = True
        games.append((game_id, title, status, created_at, expires_at, participant_count, is_expired))
    
    # Get global leaderboard: all participants from finished games, ordered by best hash
    # Note: SQLite doesn't support hex string comparison directly, so we'll do it in Python
    c.execute('''SELECT g.game_id, g.title, n.username, n.hash_value
                 FROM games g
                 INNER JOIN nonces n ON g.game_id = n.game_id
                 WHERE g.status = 'finished'
                 ORDER BY g.game_id, n.username, n.hash_value''')
    all_results = c.fetchall()
    
    # Group by game and username, get best hash for each
    leaderboard_dict = {}
    for game_id, title, username, hash_value in all_results:
        key = (game_id, title, username)
        if key not in leaderboard_dict:
            leaderboard_dict[key] = hash_value
        else:
            # Compare hashes (smaller is better)
            try:
                current_best = int(leaderboard_dict[key], 16)
                new_hash = int(hash_value, 16)
                if new_hash < current_best:
                    leaderboard_dict[key] = hash_value
            except ValueError:
                pass
    
    # Convert to list and sort by hash value
    leaderboard = [(game_id, title, username, hash_value) 
                   for (game_id, title, username), hash_value in leaderboard_dict.items()]
    leaderboard.sort(key=lambda x: int(x[3], 16) if x[3] else float('inf'))
    leaderboard = leaderboard[:100]  # Limit to top 100
    
    conn.close()
    return render_template('index.html', games=games, leaderboard=leaderboard, onion_url=ONION_URL)

@app.route('/create', methods=['GET', 'POST'])
def create_game():
    if request.method == 'POST':
        try:
            title = request.form['title'].strip()
            if not title:
                flash("Title is required!", "danger")
                return render_template('create.html', **generate_random_header_values())
            
            expires_at_str = request.form.get('expires_at', '').strip()
            if not expires_at_str:
                flash("Expiration date/time is required!", "danger")
                return render_template('create.html', **generate_random_header_values())
            
            # Parse expiration datetime
            try:
                expires_at = datetime.strptime(expires_at_str, '%Y-%m-%dT%H:%M').strftime("%Y-%m-%d %H:%M:%S")
            except ValueError:
                flash("Invalid date/time format!", "danger")
                return render_template('create.html', **generate_random_header_values())
            
            # Check if expiration is in the future
            if datetime.strptime(expires_at, "%Y-%m-%d %H:%M:%S") <= datetime.now():
                flash("Expiration date/time must be in the future!", "danger")
                return render_template('create.html', **generate_random_header_values())
            
            # Get and validate PINs
            game_pin = request.form.get('game_pin', '').strip()
            stop_pin = request.form.get('stop_pin', '').strip()
            
            if not game_pin or len(game_pin) < 4:
                flash("Game PIN is required and must be at least 4 characters!", "danger")
                return render_template('create.html', **generate_random_header_values())
            
            if not stop_pin or len(stop_pin) < 4:
                flash("Stop PIN is required and must be at least 4 characters!", "danger")
                return render_template('create.html', **generate_random_header_values())
            
            # Get Bitcoin header template fields
            try:
                version = int(request.form.get('version', '1'))
                prev_hash = request.form.get('prev_hash', '').strip()
                merkle_root = request.form.get('merkle_root', '').strip()
                timestamp = int(request.form.get('timestamp', str(int(datetime.now().timestamp()))))
                difficulty_bits = int(request.form.get('difficulty_bits', '486604799'))
            except ValueError:
                flash("Invalid header field values!", "danger")
                return render_template('create.html')
            
            # Validate hex strings
            if len(prev_hash) != 64 or not all(c in '0123456789abcdefABCDEF' for c in prev_hash):
                flash("Previous hash must be 64 hex characters (32 bytes)!", "danger")
                return render_template('create.html', **generate_random_header_values())
            
            if len(merkle_root) != 64 or not all(c in '0123456789abcdefABCDEF' for c in merkle_root):
                flash("Merkle root must be 64 hex characters (32 bytes)!", "danger")
                return render_template('create.html', **generate_random_header_values())
            
            # Normalize hex strings to lowercase
            prev_hash = prev_hash.lower()
            merkle_root = merkle_root.lower()
            
            game_id = str(uuid.uuid4())[:8]
            
            conn = sqlite3.connect('mining_games.db')
            c = conn.cursor()
            created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            game_pin_hash = hash_pin(game_pin)
            stop_pin_hash = hash_pin(stop_pin)
            
            c.execute('''INSERT INTO games 
                        (game_id, title, status, created_at, expires_at, game_pin_hash, stop_pin_hash,
                         version, prev_hash, merkle_root, timestamp, difficulty_bits)
                        VALUES (?, ?, 'active', ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                      (game_id, title, created_at, expires_at, game_pin_hash, stop_pin_hash,
                       version, prev_hash, merkle_root, timestamp, difficulty_bits))
            
            conn.commit()
            conn.close()
            flash("Mining game created successfully! Remember your PINs - Game PIN is needed for participants, Stop PIN is needed to stop the game early.", "success")
            return redirect(url_for('game', game_id=game_id))
        except Exception as e:
            flash(f"Error creating game: {str(e)}", "danger")
    
    # Generate random hex values for Previous Block Hash and Merkle Root
    return render_template('create.html', **generate_random_header_values())

@app.route('/game/<game_id>')
def game(game_id):
    conn = sqlite3.connect('mining_games.db')
    c = conn.cursor()
    c.execute('''SELECT title, status, created_at, expires_at, stop_pin_hash,
                        version, prev_hash, merkle_root, timestamp, difficulty_bits
                 FROM games WHERE game_id = ?''', (game_id,))
    game_data = c.fetchone()
    if not game_data:
        abort(404)
    
    title, status, created_at, expires_at, stop_pin_hash, version, prev_hash, merkle_root, timestamp, difficulty_bits = game_data
    
    # Check if game has expired
    is_expired = False
    if expires_at:
        expires_dt = datetime.strptime(expires_at, "%Y-%m-%d %H:%M:%S")
        if datetime.now() > expires_dt and status == 'active':
            # Auto-close expired games
            c.execute("UPDATE games SET status = 'finished' WHERE game_id = ?", (game_id,))
            conn.commit()
            status = 'finished'
            is_expired = True
        elif datetime.now() > expires_dt:
            is_expired = True
    
    # Get list of participants with nonce count and time spent (from timer)
    c.execute('''SELECT username, 
                        COUNT(*) as nonce_count,
                        AVG(COALESCE(time_spent, 0)) as avg_time_spent,
                        MIN(timestamp) as first_nonce_time
                 FROM nonces
                 WHERE game_id = ?
                 GROUP BY username
                 ORDER BY first_nonce_time ASC''', (game_id,))
    participants_raw = c.fetchall()
    
    # Process participants - use time_spent from database (recorded by timer)
    participants = []
    for username, nonce_count, avg_time_spent, first_nonce_time in participants_raw:
        # Use average time_spent (all nonces from same user should have same time_spent)
        time_spent = avg_time_spent if avg_time_spent else 0
        participants.append((username, nonce_count, time_spent, first_nonce_time))
    
    # Get leaderboard only if game is closed
    leaderboard = []
    user_details = {}  # Store all nonces for each user with timestamps
    is_closed = (status == 'finished') or is_expired
    if is_closed:
        # Get all nonces with header_timestamp, start_time, end_time, time_spent (ordered by timestamp for hashrate calculation)
        c.execute('''SELECT username, nonce_value, hash_value, timestamp, COALESCE(header_timestamp, ?) as header_timestamp,
                            COALESCE(start_time, timestamp) as start_time, COALESCE(end_time, timestamp) as end_time,
                            COALESCE(time_spent, 0) as time_spent
                     FROM nonces
                     WHERE game_id = ?
                     ORDER BY timestamp ASC''', (timestamp, game_id))
        all_nonces_by_time = c.fetchall()
        
        # Also get nonces ordered by hash for best hash calculation
        c.execute('''SELECT username, nonce_value, hash_value, timestamp, COALESCE(header_timestamp, ?) as header_timestamp,
                            COALESCE(start_time, timestamp) as start_time, COALESCE(end_time, timestamp) as end_time,
                            COALESCE(time_spent, 0) as time_spent
                     FROM nonces
                     WHERE game_id = ?
                     ORDER BY username, CAST(hash_value AS INTEGER) ASC''', (timestamp, game_id))
        all_nonces = c.fetchall()
        
        # Group by username and get best hash for each, also store all nonces and calculate hashrate
        user_best = {}
        user_hashrate = {}
        
        for username, nonce_value, hash_value, submission_timestamp, header_timestamp, start_time, end_time, time_spent in all_nonces:
            # Store all nonces for this user
            if username not in user_details:
                user_details[username] = []
            user_details[username].append({
                'nonce': nonce_value,
                'hash': hash_value,
                'submission_time': submission_timestamp,
                'header_timestamp': header_timestamp
            })
            
            # Track time_spent for hashrate calculation (use time_spent from timer, recorded in DB)
            if username not in user_hashrate:
                user_hashrate[username] = {
                    'time_spent': time_spent,
                    'count': 0
                }
            # Use the time_spent value (should be same for all nonces from same user)
            # If time_spent is 0 or None, we'll calculate from start/end times as fallback
            if time_spent and time_spent > 0:
                user_hashrate[username]['time_spent'] = time_spent
            user_hashrate[username]['count'] += 1
            
            # Track best hash for leaderboard
            if username not in user_best:
                user_best[username] = (nonce_value, hash_value, submission_timestamp, header_timestamp)
            else:
                # Compare hashes (smaller is better) - compare as integers
                try:
                    current_best_hash = int(user_best[username][1], 16)
                    new_hash = int(hash_value, 16)
                    if new_hash < current_best_hash:
                        user_best[username] = (nonce_value, hash_value, submission_timestamp, header_timestamp)
                except ValueError:
                    # If hash is not valid hex, keep current best
                    pass
        
        # Calculate hashrate for each user using time_spent from timer (recorded in DB)
        for username in user_hashrate:
            time_spent = user_hashrate[username].get('time_spent', 0)
            
            # If time_spent is 0 or None, fallback to calculating from start/end times
            if not time_spent or time_spent <= 0:
                # Try to get from database
                c.execute('''SELECT AVG(COALESCE(time_spent, 0)) FROM nonces 
                           WHERE game_id = ? AND username = ?''', (game_id, username))
                db_time_spent = c.fetchone()[0]
                if db_time_spent and db_time_spent > 0:
                    time_spent = db_time_spent
                else:
                    # Fallback: use submission timestamps
                    if username in user_details and len(user_details[username]) > 0:
                        first_ts = datetime.strptime(user_details[username][0]['submission_time'], "%Y-%m-%d %H:%M:%S")
                        last_ts = datetime.strptime(user_details[username][-1]['submission_time'], "%Y-%m-%d %H:%M:%S")
                        time_spent = (last_ts - first_ts).total_seconds()
                    else:
                        time_spent = 1.0
            
            # If time difference is 0 or negative, assume minimum 1 second
            if time_spent <= 0:
                time_spent = 1.0
            
            nonce_count = user_hashrate[username]['count']
            hashrate_per_sec = nonce_count / time_spent
            hashrate_per_min = hashrate_per_sec * 60
            
            user_hashrate[username]['hashrate_per_sec'] = hashrate_per_sec
            user_hashrate[username]['hashrate_per_min'] = hashrate_per_min
            user_hashrate[username]['time_diff'] = time_spent
        
        # Convert to list and sort by hash value (smallest wins), include hashrate
        leaderboard = []
        for username, (nonce_value, hash_value, submission_timestamp, header_timestamp) in user_best.items():
            hashrate_info = user_hashrate.get(username, {})
            leaderboard.append((
                username, 
                nonce_value, 
                hash_value, 
                submission_timestamp, 
                header_timestamp,
                hashrate_info.get('hashrate_per_sec', 0),
                hashrate_info.get('hashrate_per_min', 0)
            ))
        leaderboard.sort(key=lambda x: int(x[2], 16) if x[2] else float('inf'))
        
        # Calculate total game hashrate (sum of all individual participant hashrates)
        total_hashrate_per_sec = 0
        total_hashrate_per_min = 0
        if user_hashrate:
            # Sum all individual hashrates
            for username in user_hashrate:
                hashrate_info = user_hashrate.get(username, {})
                total_hashrate_per_sec += hashrate_info.get('hashrate_per_sec', 0)
                total_hashrate_per_min += hashrate_info.get('hashrate_per_min', 0)
    else:
        total_hashrate_per_sec = 0
        total_hashrate_per_min = 0
    
    conn.close()
    
    # Calculate hashrate for user_details using time_spent from database (recorded by timer)
    user_details_with_hashrate = {}
    if is_closed and user_details:
        # Get time_spent for each user from database
        conn = sqlite3.connect('mining_games.db')
        c = conn.cursor()
        for username, details in user_details.items():
            if len(details) > 0:
                # Get time_spent from database (recorded by timer)
                c.execute('''SELECT AVG(COALESCE(time_spent, 0)) as avg_time_spent
                             FROM nonces
                             WHERE game_id = ? AND username = ?''', (game_id, username))
                time_result = c.fetchone()
                time_spent = time_result[0] if time_result and time_result[0] else 0
                
                # If time_spent is 0, fallback to calculating from timestamps
                if not time_spent or time_spent <= 0:
                    first_ts = datetime.strptime(details[0]['submission_time'], "%Y-%m-%d %H:%M:%S")
                    last_ts = datetime.strptime(details[-1]['submission_time'], "%Y-%m-%d %H:%M:%S")
                    time_spent = (last_ts - first_ts).total_seconds()
                
                if time_spent <= 0:
                    time_spent = 1.0
                
                nonce_count = len(details)
                hashrate_per_sec = nonce_count / time_spent
                hashrate_per_min = hashrate_per_sec * 60
                
                user_details_with_hashrate[username] = {
                    'details': details,
                    'hashrate_per_sec': hashrate_per_sec,
                    'hashrate_per_min': hashrate_per_min,
                    'time_diff': time_spent
                }
            else:
                user_details_with_hashrate[username] = {
                    'details': details,
                    'hashrate_per_sec': 0,
                    'hashrate_per_min': 0,
                    'time_diff': 0
                }
        conn.close()
    else:
        user_details_with_hashrate = {username: {'details': details, 'hashrate_per_sec': 0, 'hashrate_per_min': 0, 'time_diff': 0} 
                                      for username, details in user_details.items()}
    
    # Generate full URL for QR code
    game_url = f"{DOMAIN}{url_for('game', game_id=game_id)}"
    
    return render_template('game.html',
                         game_id=game_id,
                         title=title,
                         status=status,
                         created_at=created_at,
                         expires_at=expires_at,
                         is_expired=is_expired,
                         is_closed=is_closed,
                         participants=participants,
                         leaderboard=leaderboard,
                         user_details=user_details_with_hashrate,
                         total_hashrate_per_sec=total_hashrate_per_sec,
                         total_hashrate_per_min=total_hashrate_per_min,
                         version=version,
                         prev_hash=prev_hash,
                         merkle_root=merkle_root,
                         timestamp=timestamp,
                         difficulty_bits=difficulty_bits,
                         game_url=game_url,
                         has_stop_pin=bool(stop_pin_hash))

@app.route('/game/<game_id>/mine', methods=['GET', 'POST'])
def mine_game(game_id):
    conn = sqlite3.connect('mining_games.db')
    c = conn.cursor()
    c.execute('''SELECT title, status, expires_at, game_pin_hash,
                        version, prev_hash, merkle_root, timestamp, difficulty_bits
                 FROM games WHERE game_id = ?''', (game_id,))
    game_data = c.fetchone()
    if not game_data:
        abort(404)
    
    title, status, expires_at, game_pin_hash, version, prev_hash, merkle_root, timestamp, difficulty_bits = game_data
    
    # Check if game has expired
    is_expired = False
    if expires_at:
        expires_dt = datetime.strptime(expires_at, "%Y-%m-%d %H:%M:%S")
        if datetime.now() > expires_dt:
            is_expired = True
            if status == 'active':
                c.execute("UPDATE games SET status = 'finished' WHERE game_id = ?", (game_id,))
                conn.commit()
                status = 'finished'
    
    if status != 'active' or is_expired:
        flash("The game is not active or has expired, you cannot participate!", "danger")
        conn.close()
        return redirect(url_for('game', game_id=game_id))
    
    if request.method == 'POST':
        # Get and verify game PIN
        game_pin = request.form.get('game_pin', '').strip()
        if not game_pin:
            flash("Game PIN is required!", "danger")
            conn.close()
            return render_template('mine.html', game_id=game_id, title=title,
                                 version=version, prev_hash=prev_hash, merkle_root=merkle_root,
                                 timestamp=timestamp, difficulty_bits=difficulty_bits)
        
        if not verify_pin(game_pin, game_pin_hash):
            flash("Invalid Game PIN! Please check your PIN and try again.", "danger")
            conn.close()
            return render_template('mine.html', game_id=game_id, title=title,
                                 version=version, prev_hash=prev_hash, merkle_root=merkle_root,
                                 timestamp=timestamp, difficulty_bits=difficulty_bits)
        
        # Normalize name: lowercase and remove all spaces
        username = request.form['username'].strip().lower().replace(' ', '')
        
        if not username:
            flash("Username is required!", "danger")
            conn.close()
            return render_template('mine.html', game_id=game_id, title=title,
                                 version=version, prev_hash=prev_hash, merkle_root=merkle_root,
                                 timestamp=timestamp, difficulty_bits=difficulty_bits)
        
        # Get nonces from form (100 nonces) - accept both decimal and hex format
        nonces = []
        for i in range(1, 101):
            nonce_str = request.form.get(f'nonce_{i}', '').strip()
            if nonce_str:
                try:
                    # Try to parse as hex first (with or without 0x prefix)
                    if nonce_str.startswith('0x') or nonce_str.startswith('0X'):
                        nonce_value = int(nonce_str, 16)
                    elif all(c in '0123456789abcdefABCDEF' for c in nonce_str) and len(nonce_str) <= 8:
                        # If it looks like hex (only hex chars and <= 8 chars), try hex
                        nonce_value = int(nonce_str, 16)
                    else:
                        # Otherwise parse as decimal
                        nonce_value = int(nonce_str, 10)
                    
                    if nonce_value < 0 or nonce_value > 0xFFFFFFFF:
                        flash(f"Nonce {i} must be between 0 and 4294967295 (or 0x0 to 0xFFFFFFFF in hex)!", "danger")
                        conn.close()
                        return render_template('mine.html', game_id=game_id, title=title,
                                             version=version, prev_hash=prev_hash, merkle_root=merkle_root,
                                             timestamp=timestamp, difficulty_bits=difficulty_bits)
                    nonces.append(nonce_value)
                except ValueError:
                    flash(f"Nonce {i} must be a valid integer (decimal) or hex value (e.g., 0x1234 or 1234)!", "danger")
                    conn.close()
                    return render_template('mine.html', game_id=game_id, title=title,
                                         version=version, prev_hash=prev_hash, merkle_root=merkle_root,
                                         timestamp=timestamp, difficulty_bits=difficulty_bits)
        
        if len(nonces) == 0:
            flash("You must provide at least one nonce!", "danger")
            conn.close()
            return render_template('mine.html', game_id=game_id, title=title,
                                 version=version, prev_hash=prev_hash, merkle_root=merkle_root,
                                 timestamp=timestamp, difficulty_bits=difficulty_bits)
        
        # Get timestamp from form (defaults to game template timestamp if not provided)
        user_timestamp_str = request.form.get('header_timestamp', '').strip()
        if user_timestamp_str:
            try:
                user_timestamp = int(user_timestamp_str)
                if user_timestamp < 0 or user_timestamp > 0xFFFFFFFF:
                    flash("Timestamp must be between 0 and 4294967295 (32-bit unsigned integer)!", "danger")
                    conn.close()
                    return render_template('mine.html', game_id=game_id, title=title,
                                         version=version, prev_hash=prev_hash, merkle_root=merkle_root,
                                         timestamp=timestamp, difficulty_bits=difficulty_bits)
            except ValueError:
                flash("Timestamp must be a valid integer!", "danger")
                conn.close()
                return render_template('mine.html', game_id=game_id, title=title,
                                     version=version, prev_hash=prev_hash, merkle_root=merkle_root,
                                     timestamp=timestamp, difficulty_bits=difficulty_bits)
        else:
            # Use default timestamp from game template
            user_timestamp = timestamp
        
        # Check if user has already participated
        c.execute('''SELECT COUNT(*) FROM nonces WHERE game_id = ? AND username = ?''',
                  (game_id, username))
        if c.fetchone()[0] > 0:
            flash("You have already participated in this game! Each user can only participate once.", "danger")
            conn.close()
            return redirect(url_for('game', game_id=game_id))
        
        # Get start and end times from form
        start_time_str = request.form.get('start_time', '').strip()
        end_time_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # Get time_spent from form (calculated from remaining time: 300 - timeLeft)
        time_spent_str = request.form.get('time_spent', '').strip()
        try:
            if time_spent_str:
                time_spent = float(time_spent_str)
                # Ensure time_spent is between 0 and 300 (5 minutes)
                if time_spent < 0:
                    time_spent = 0.0
                elif time_spent > 300:
                    time_spent = 300.0
            else:
                # If not provided, assume full time was used (fallback)
                time_spent = 300.0
        except (ValueError, TypeError):
            # Fallback: assume full time was used
            time_spent = 300.0
        
        # If start_time not provided, use current time minus estimated time (fallback)
        if not start_time_str:
            # Estimate start time: assume user took some time to fill the form
            # Use end_time as fallback (will result in hashrate = nonce_count / 1 second minimum)
            start_time_str = end_time_str
        
        # Calculate hashes for each nonce and store them
        timestamp_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        for nonce_value in nonces:
            hash_value = calculate_block_hash(version, prev_hash, merkle_root, user_timestamp, difficulty_bits, nonce_value)
            c.execute('''INSERT INTO nonces (game_id, username, nonce_value, hash_value, timestamp, header_timestamp, start_time, end_time, time_spent)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                      (game_id, username, nonce_value, hash_value, timestamp_str, user_timestamp, start_time_str, end_time_str, time_spent))
        
        conn.commit()
        conn.close()
        flash("Nonces submitted successfully! Your hashes will be calculated when the game ends.", "success")
        return redirect(url_for('game', game_id=game_id))
    
    conn.close()
    return render_template('mine.html', game_id=game_id, title=title,
                         version=version, prev_hash=prev_hash, merkle_root=merkle_root,
                         timestamp=timestamp, difficulty_bits=difficulty_bits)

@app.route('/game/<game_id>/stop', methods=['POST'])
def stop_game(game_id):
    conn = sqlite3.connect('mining_games.db')
    c = conn.cursor()
    c.execute("SELECT status, stop_pin_hash FROM games WHERE game_id = ?", (game_id,))
    game_data = c.fetchone()
    if not game_data:
        abort(404)
    
    status, stop_pin_hash = game_data
    
    if status == 'finished':
        flash("Game is already finished!", "info")
        conn.close()
        return redirect(url_for('game', game_id=game_id))
    
    # Get and verify stop PIN
    stop_pin = request.form.get('stop_pin', '').strip()
    if not stop_pin:
        flash("Stop PIN is required!", "danger")
        conn.close()
        return redirect(url_for('game', game_id=game_id))
    
    if not verify_pin(stop_pin, stop_pin_hash):
        flash("Invalid Stop PIN! Please check your PIN and try again.", "danger")
        conn.close()
        return redirect(url_for('game', game_id=game_id))
    
    # Stop the game
    c.execute("UPDATE games SET status = 'finished' WHERE game_id = ?", (game_id,))
    conn.commit()
    conn.close()
    flash("Game stopped successfully!", "success")
    return redirect(url_for('game', game_id=game_id))

if __name__ == '__main__':
    app.run(debug=True, port=5006)
