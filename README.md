# DTH Service - SciLedger

**Status: In Development**

## Native equations

DTH converts native DOCX equations (Word OMML) to MathML in the returned HTML,
including inline equations, display equations, fractions, roots, integrals,
summations, matrices and equation arrays. Equations in table cells are retained.
The API also returns `equationCount`. The MathML can be displayed directly in
modern browsers and Chromium PDF exports; no external rendering service is used.

Installing `requirements.txt` installs **pypandoc_binary**, which includes Pandoc
and is detected automatically even when Pandoc is not on `PATH`. Existing
`PANDOC_PATH` or system Pandoc installations take precedence. The Dockerfile also
installs system Pandoc. Rebuild the DTH image to deploy this
change. Pandoc is only invoked for files that contain native equations, once per
document, with a 30-second timeout. Missing dependencies or incomplete equation
conversion fail the request instead of returning an article with missing math.

For Google Docs, export the article as `.docx`. Mathematical structure is retained
only when that export contains native OMML equations. Images, legacy Equation
Editor/OLE objects, direct Google Docs links and `.tex` files are not converted
into editable mathematical structure by this endpoint.

Run equation and table regression tests with Pandoc installed:

```sh
python -B -m pytest tests/test_equations.py tests/test_table_merges.py
```

When upgrading a service started directly with Python (without Docker), install
the updated requirements using that service's virtual environment and restart
the service. A missing Pandoc dependency returns HTTP 503; unconvertible native
equations return HTTP 422 instead of being wrapped in an HTTP 400 response.

A DOCX-to-HTML conversion service with image processing, developed as part of the SciLedger project.

## Technologies Used

### Backend
- **FastAPI** – Modern web framework for APIs
- **python-docx** – DOCX document processing
- **Uvicorn** – High-performance ASGI server
- **python-multipart** – File upload support
- **Requests** – HTTP client for image uploads

### Design Patterns
- **MVC** – Separation between routes, business logic, and processing
- **Dependency Injection** – Flexible configuration via environment variables
- **Error Handling** – Centralized exception handling
- **RESTful API** – Standardized endpoints

## Installation

### Prerequisites
- Python 3.10+
- Git

### Clone the repository
```bash
git clone <repository-url>
cd dth-service
```

### Set up virtual environment

**Windows:**
```powershell
python -m venv venv
.\venv\Scripts\activate
```

**Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### Install dependencies
```bash
pip install -r requirements.txt
```

## Usage

### Start the server

**Windows:**
```powershell
.\venv\Scripts\activate
uvicorn src.main:app --reload
```

**Linux:**
```bash
source venv/bin/activate
uvicorn src.main:app --host 127.0.0.1 --port 8000
```

Service available at:
- **API:** http://127.0.0.1:8000
- **Docs:** http://127.0.0.1:8000/docs

### Running Tests

**Windows:**
```powershell
pytest tests\test_api.py -v        # Run all tests
pytest tests\test_api.py -v -s     # With console output
```

**Linux:**
```bash
pytest tests/test_api.py -v        # Run all tests
pytest tests/test_api.py -v -s     # With console output
```

## API Endpoints

### Convert DOCX to HTML
```http
POST /api/convert
Content-Type: multipart/form-data

file: document.docx
```

**Response:**
```json
{
  "html": "<converted html content>"
}
```

## Project Structure

```
dth-service/
├── src/
│   ├── api/          # API routes
│   ├── core/         # Business logic
│   └── main.py       # Application entry point
├── tests/            # Test files
└── requirements.txt  # Dependencies
```

## Configuration

- **SciLedger image upload URL:** set `SCILEDGER_URL` to the SciLedger origin used by this DTH instance (for example, `http://127.0.0.1:5173` for local development or `http://127.0.0.1:3000` on the production server). If unset, it uses `https://sciledger.imd.ufrn.br`. The URL must accept `POST /api/images/uploadraw` directly; redirects are rejected.
- **DTH Service Port:** 8000

## Dependencies

- fastapi
- python-docx
- uvicorn
- pytest
- requests

## Production Deployment

### Using PM2 (Linux)

1. **Create the deployment script:**
```bash
cat > ~/dth_deploy.sh << 'EOL'
#!/bin/bash

# Navigate to project directory
cd /var/www/dth-service

# Activate virtual environment
source venv/bin/activate

# Pull latest changes
git stash
git pull origin main

# Install/update dependencies
pip install -r requirements.txt

# Stop existing PM2 process if exists
pm2 delete dth-service || true

# Start with PM2 (localhost only)
pm2 start "venv/bin/uvicorn src.main:app --host 127.0.0.1 --port 8000" --name "dth-service"

# Save PM2 process list
pm2 save
EOL
```

2. **Make it executable and run:**
```bash
chmod +x ~/dth_deploy.sh
~/dth_deploy.sh
```

3. **Verify deployment:**
```bash
pm2 status
curl http://127.0.0.1:8000/docs
pm2 logs dth-service
```

### Common PM2 commands:
```bash
pm2 restart dth-service    # Restart service
pm2 stop dth-service       # Stop service
pm2 delete dth-service     # Remove service
pm2 logs dth-service       # View logs
pm2 save                   # Save process list
```

### Deployment Notes
- Runs on http://127.0.0.1:8000 (internal only)
- Auto-restart enabled
- Starts automatically on system reboot
- Monitored by PM2

## License

This project is licensed under the MIT License. See the LICENSE file for more details.
