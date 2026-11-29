# SecurePay — complete Django learning project

## Features
- Register, log in and log out using Django authentication
- New accounts receive a simulated £2,500 wallet balance
- Demo deposits and transfers between registered users
- Transaction history with search and risk/type filters
- Rule-based low/medium/high transfer risk assessment
- Admin pages for inspecting wallets and transactions
- CSRF protection on forms and password hashing via Django

## Run on Windows (PowerShell)
1. Install Python 3.10 or newer.
2. Open this folder in VS Code.
3. Open Terminal and create a virtual environment:

   `py -m venv venv`

4. Activate it:

   `venv\Scripts\Activate.ps1`

   If PowerShell blocks activation, use Command Prompt and run `venv\Scripts\activate.bat`.

5. Install dependencies:

   `py -m pip install -r requirements.txt`

6. Create database tables:

   `py manage.py makemigrations banking`

   `py manage.py migrate`

7. Start the development server:

   `py manage.py runserver`

8. Open `http://127.0.0.1:8000/` in your browser.

## Test the transfer
- Register two separate users in two browser sessions (or log out and register another).
- Log in as the sender and use the recipient's exact username.
- Try a small transfer first.
- The current demo fraud rules flag amounts of £1,800 and above as at least medium risk, and block a high-risk transfer (normally £2,500 or above).
- A blocked transfer is recorded in history and does not change wallet balances.

## Admin
Create an administrator with `py manage.py createsuperuser`, then visit `/admin/`.

## Important security and scope notes
This is a local educational prototype, not production banking software. Deposits create simulated funds; transfers update only the local demo wallets. Do not enter real banking credentials or personal financial information. Before any public deployment, replace the development secret key, set `DEBUG=False`, configure `ALLOWED_HOSTS`, HTTPS, secure cookies, database backups, logging, rate limiting, stronger fraud controls, and professional security review. SQLite is suitable for local learning, not concurrent financial workloads.
