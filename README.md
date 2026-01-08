# SpritzMining

A Bitcoin mining competition platform where participants compete to find the smallest hash value by submitting nonces.

## Features

- **Bitcoin Block Header Template**: Each game uses a fixed Bitcoin block header template with configurable fields (version, previous hash, merkle root, timestamp, difficulty bits)
- **Nonce Submission**: Participants can submit up to 100 nonces per game
- **1-Minute Timer**: Participants have exactly 1 minute to submit their nonces
- **Hash Calculation**: System calculates double SHA256 hash for each submitted nonce
- **Leaderboard**: Winners are determined by the smallest hash value (lowest wins)
- **PIN Protection**: Game PIN for participants, Stop PIN for game creators

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Run the application:
```bash
python app.py
```

The application will run on `http://localhost:5006` by default.

## Usage

### Creating a Game

1. Navigate to the home page and click "Create New Game"
2. Fill in:
   - Game title
   - Expiration date/time
   - Game PIN (for participants)
   - Stop PIN (to stop game early)
   - Bitcoin block header template fields:
     - Version (typically 1)
     - Previous block hash (64 hex characters)
     - Merkle root (64 hex characters)
     - Timestamp (Unix timestamp)
     - Difficulty bits (compact format, default: 486604799)

### Participating in a Game

1. Navigate to a game page
2. Click "Participate in Mining"
3. Enter:
   - Game PIN
   - Username
   - Up to 100 nonce values (32-bit unsigned integers: 0 to 4,294,967,295)
4. Submit within 1 minute

### Viewing Results

After a game ends (either by expiration or manual stop), the leaderboard shows:
- Rank
- Participant username
- Best nonce submitted
- Best hash value (smallest wins)
- Submission timestamp

## Bitcoin Block Header Structure

The Bitcoin block header is 80 bytes:
- Version (4 bytes, little-endian)
- Previous block hash (32 bytes, little-endian)
- Merkle root (32 bytes, little-endian)
- Timestamp (4 bytes, little-endian)
- Difficulty bits (4 bytes, little-endian)
- Nonce (4 bytes, little-endian)

The system calculates the block hash using double SHA256:
1. Pack all header fields (with nonce) into 80 bytes
2. Apply SHA256
3. Apply SHA256 again
4. Return the hash as a hex string

## Environment Variables

- `SPRITZMINING_DOMAIN`: Domain for generating QR codes (default: `https://mining.satoshispritz.it`)
- `ONION_URL`: Onion service URL (default: `http://spritzmining.onion`)

## Database

The application uses SQLite with the following tables:
- `games`: Stores game information and Bitcoin header template
- `nonces`: Stores participant nonces and calculated hashes

## License

See LICENSE file for details.
