# Quick Start Guide

Get up and running with the AI Readiness Assessment tool in 5 minutes.

## Option 1: Automated Setup (Recommended)

```bash
# 1. Make the setup script executable (if not already)
chmod +x setup.sh

# 2. Run the setup script
./setup.sh

# 3. Activate the environment
conda activate ai_readiness

# 4. (Optional) Create sample data for testing
python create_sample_data.py

# 5. Start the application
python app.py
```

Open your browser to: **http://localhost:5000**

## Option 2: Manual Setup

```bash
# 1. Create conda environment
conda create -n ai_readiness python=3.10 -y
conda activate ai_readiness

# 2. Install dependencies
pip install -r requirements.txt

# 3. Initialize database
python -c "from app import init_db; init_db()"

# 4. (Optional) Create sample data
python create_sample_data.py

# 5. Start the application
python app.py
```

## Testing the Application

If you ran `create_sample_data.py`, you can log in with these credentials:

**Regular User:**
- Email: `john.builder@acme.com`
- Password: `password123`

**PE Admin (to view all companies):**
- Email: `admin@pe-firm.com`
- Password: `password123`

## First Steps

1. **Register**: Create your account with your work email
   - Your company will be auto-created from your email domain

2. **Take an Assessment**: Complete your first assessment
   - Choose your role: Builder, Business User, or Manager
   - Rate yourself L0-L4 on each category
   - Add evidence and links to support your scores

3. **View Results**:
   - Dashboard shows your company's OARS score
   - Heatmaps visualize category performance
   - Trends show progress over time

4. **Monthly Tracking**: Come back each month to take new assessments and track improvement

## Stopping the Application

Press `Ctrl+C` in the terminal where the app is running.

## Next Steps

- See [README.md](README.md) for full documentation
- Customize rubrics in `rubric_config.py`
- Grant PE admin access: See README.md "For PE Admins" section

## Troubleshooting

**"Port already in use":**
```bash
# Change port in app.py (last line) or kill the process using the port
lsof -ti:5000 | xargs kill -9
```

**"Module not found":**
```bash
# Make sure you're in the correct environment
conda activate ai_readiness
pip install -r requirements.txt
```

**Database errors:**
```bash
# Reset the database
rm ai_readiness.db
python -c "from app import init_db; init_db()"
```
