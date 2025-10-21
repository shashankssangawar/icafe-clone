# iCafe Manager

A comprehensive desktop application for managing internet cafes, built with Python and PyQt6.

## Features

- **User Account Management**
  - Customer account creation and management
  - Membership levels and discounts
  - User activity tracking
  - Role-based access control

- **Session Management**
  - Real-time computer session tracking
  - Automatic time and billing calculation
  - Remote session control
  - Usage monitoring

- **Billing System**
  - Flexible pricing plans
  - Multiple payment methods
  - Invoice generation
  - Financial reporting

- **System Monitoring**
  - Real-time computer status
  - Resource usage tracking
  - Network monitoring
  - Maintenance scheduling

- **Reporting & Analytics**
  - Financial reports
  - Usage statistics
  - Customer analytics
  - Trend visualization

- **Security**
  - Secure authentication
  - SSL/TLS encryption
  - Activity logging
  - Data backup

## Installation

1. Clone the repository:
```bash
git clone https://github.com/yourusername/icafe-manager.git
cd icafe-manager
```

2. Create and activate a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or
.\venv\Scripts\activate  # Windows
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Configure the application:
```bash
cp .env.example .env
# Edit .env with your settings
```

5. Initialize the database:
```bash
python src/common/database.py
```

## Usage

1. Start the server:
```bash
python src/server/server_app.py
```

2. Launch the client application:
```bash
python src/main.py
```

## Configuration

The application can be configured through:
- Environment variables (.env file)
- Settings interface in the application
- Command-line arguments

### Environment Variables

- `DATABASE_URL`: Database connection string
- `SERVER_HOST`: Server hostname
- `SERVER_PORT`: Server port
- `SSL_ENABLED`: Enable/disable SSL
- `DEBUG_MODE`: Enable/disable debug logging

## Development

### Project Structure
```
icafe_manager/
├── src/
│   ├── client/
│   │   ├── views/
│   │   │   ├── login.py
│   │   │   ├── dashboard.py
│   │   │   ├── session_management.py
│   │   │   ├── user_management.py
│   │   │   ├── monitoring.py
│   │   │   ├── billing.py
│   │   │   ├── reports.py
│   │   │   └── settings.py
│   │   └── client_app.py
│   ├── server/
│   │   └── server_app.py
│   └── common/
│       ├── database.py
│       └── models.py
├── tests/
├── docs/
├── requirements.txt
└── README.md
```

### Running Tests
```bash
pytest tests/
```

### Building Executables
```bash
pyinstaller src/main.py --name icafe-manager --windowed
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For support, please:
- Open an issue on GitHub
- Contact support@icafemanager.com
- Visit our documentation at docs.icafemanager.com
