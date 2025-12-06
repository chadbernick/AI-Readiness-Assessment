# User Management System - Complete Guide

## Overview

The AI Readiness Assessment tool now includes a comprehensive role-based user management system with invitation flows, access controls, and premium UI design.

## System Architecture

### Role Hierarchy

The system implements a three-tier role hierarchy:

#### 1. PE Admin (system_role='pe_admin')
**Highest level of access**
- Full visibility to all companies in the portfolio
- Can invite Company Admins to any company
- Can create/delete/disable other PE Admins
- Can view all company reports and dashboards
- Access via `/admin/users` route

**Key Capabilities:**
- View and manage all users across all companies
- Invite users with any role (PE Admin, Company Admin, User)
- Enable/disable user accounts
- Delete user accounts (use with caution)
- Filter users by company, role, and status

#### 2. Company Admin (system_role='company_admin')
**Company-level administrative access**
- Can only see their own company's data
- Can invite regular users (builder, business_user, manager) to their company
- Can invite other Company Admins within their company
- Cannot manage PE Admins (they're hidden from view)
- Access via `/company/users` route

**Key Capabilities:**
- View and manage users within their company
- Invite users to their company
- Enable/disable users (cannot delete)
- Filter users by role and status

#### 3. Regular Users (system_role='user')
**Standard user access**
- Assessment roles: builder, business_user, manager
- Can only take assessments and view their own data
- Cannot invite others
- No access to user management features

## Database Schema

### Users Table (Enhanced)
```sql
- system_role: 'pe_admin', 'company_admin', 'user'
- status: 'active', 'disabled'
- invited_by: Foreign key to users.id
- invited_at: Timestamp of invitation acceptance
- last_login_at: Last successful login timestamp
```

### Invitations Table
```sql
- email: Invited user's email
- token: Secure random token (URL-safe)
- invited_by_user_id: Who sent the invitation
- company_id: Target company
- system_role: Role to be assigned
- assessment_role: Assessment role (builder/business_user/manager)
- status: 'pending', 'accepted', 'expired', 'revoked'
- expires_at: Invitation expiration (7 days from creation)
- created_at: When invitation was created
- accepted_at: When invitation was accepted
```

## Routes and Access Control

### PE Admin Routes
All routes require `@require_pe_admin` decorator:

- `GET /admin/users` - List all users across all companies
- `GET /admin/users/invite` - Show invitation form
- `POST /admin/users/invite` - Create and send invitation
- `POST /admin/users/<id>/disable` - Disable a user account
- `POST /admin/users/<id>/enable` - Enable a user account
- `POST /admin/users/<id>/delete` - Permanently delete a user

### Company Admin Routes
All routes require `@require_company_admin_or_pe_admin` decorator:

- `GET /company/users` - List users in my company
- `GET /company/users/invite` - Show invitation form
- `POST /company/users/invite` - Create and send invitation (company scoped)
- `POST /company/users/<id>/disable` - Disable user in my company
- `POST /company/users/<id>/enable` - Enable user in my company

### Invitation Routes
- `GET /invitations` - View invitations I've sent (Admin only)
- `GET /invite/accept/<token>` - Public invitation acceptance page
- `POST /invite/accept/<token>` - Create account from invitation

### Utility Routes
- `GET /unauthorized` - Friendly access denied page

## Invitation Flow

### 1. Creating an Invitation

**PE Admin Invitation:**
```python
# Navigate to /admin/users/invite
# Fill in:
- Email address
- Company (dropdown of all companies)
- System Role (PE Admin, Company Admin, User)
- Assessment Role (if system_role = user)
```

**Company Admin Invitation:**
```python
# Navigate to /company/users/invite
# Fill in:
- Email address (company is pre-filled)
- System Role (Company Admin or User only)
- Assessment Role
```

### 2. Sending the Invitation

- System generates a secure token: `secrets.token_urlsafe(32)`
- Invitation expires in 7 days
- Invitation URL: `http://yoursite.com/invite/accept/{token}`
- Currently logs to console (replace with real email service)

### 3. Accepting the Invitation

**Invitation Link Flow:**
1. User clicks invitation link
2. System validates:
   - Token exists and matches
   - Status is 'pending'
   - Not expired (< 7 days)
3. Shows beautiful signup form with:
   - Email (pre-filled, read-only)
   - Company (pre-filled, read-only)
   - Role information
   - First Name (user enters)
   - Last Name (user enters)
   - Password (min 8 characters)
   - Confirm Password
   - Terms acceptance checkbox
4. Creates user account with specified roles
5. Marks invitation as 'accepted'
6. Redirects to login page

## Security Features

### Authorization Decorators

**@require_pe_admin**
```python
- Checks if user is logged in
- Verifies system_role = 'pe_admin'
- Verifies account status = 'active'
- Redirects to /unauthorized if fails
```

**@require_company_admin_or_pe_admin**
```python
- Checks if user is logged in
- Verifies system_role in ('pe_admin', 'company_admin')
- Verifies account status = 'active'
- Redirects to /unauthorized if fails
```

**@require_active_user**
```python
- Checks if user is logged in
- Verifies account status = 'active'
- Forces logout if disabled
```

### Login Security

Enhanced login route now:
- Checks account status before allowing login
- Updates last_login_at timestamp
- Stores system_role in session
- Prevents disabled users from accessing system
- Shows friendly error message for disabled accounts

### Data Isolation

**Company Admin Protection:**
- Queries filter by company_id automatically
- Cannot see users from other companies
- PE Admins are hidden from their view
- Cannot invite users to other companies

**Self-Protection:**
- Users cannot disable their own account
- Users cannot delete their own account
- Prevents accidental lockout

## Premium UI Components

### Design System Classes

**Metric Cards:**
```css
.stat-card - Glassmorphism card for statistics
.stat-value - Large gradient number display
.stat-label - Small uppercase label
```

**Status Badges:**
```css
.status-badge-active - Green badge for active users
.status-badge-disabled - Red badge for disabled users
.status-badge-pending - Yellow badge for pending invitations
```

**Role Badges:**
```css
.role-badge - Purple badge for regular users
.role-badge-pe-admin - Pink badge for PE Admins
.role-badge-company-admin - Cyan badge for Company Admins
```

**Action Buttons:**
```css
.btn-gradient-cyan - Cyan to blue gradient (primary action)
.btn-gradient-purple - Purple gradient (secondary action)
.btn-danger - Red transparent button (destructive action)
.btn-success - Green transparent button (positive action)
```

### User Management Tables

**Features:**
- Sortable columns (coming soon)
- Filterable by company, role, status
- Color-coded status indicators
- Inline action buttons
- Responsive design
- Hover effects for better UX

### Form Styling

**Modern Form Elements:**
- Floating labels
- Focus states with glow effect
- Password strength indicator
- Radio button groups
- Custom select dropdowns
- Client-side validation
- Real-time feedback

## Testing

### Test Suite

Run the test suite to verify functionality:

```bash
python3 test_user_management.py
```

**Test Coverage:**
- Database schema validation
- Test user creation (all roles)
- Invitation creation
- User statistics
- Login credentials display

### Test Accounts

**PE Admin:**
```
Email: pe.admin@cterminal.com
Password: password123
Access: Full system access
```

**Company Admin:**
```
Email: company.admin@testcompany.com
Password: password123
Access: Test Company user management
```

**Regular User:**
```
Email: user@testcompany.com
Password: password123
Access: Standard user features
```

**Disabled User:**
```
Email: disabled.user@testcompany.com
Password: password123
Access: Cannot login (account disabled)
```

## Verification Checklist

✅ PE Admin can invite Company Admin
✅ PE Admin can invite other PE Admins
✅ PE Admin can disable/enable users
✅ Company Admin can only see/manage their company's users
✅ Company Admin cannot see or manage PE Admins
✅ Disabled users cannot log in
✅ Invitation tokens work correctly
✅ Expired invitations are rejected
✅ Navigation shows correct options based on role
✅ All routes enforce proper authorization
✅ Premium UI design with glassmorphism
✅ Color-coded status and role badges

## Navigation Updates

**Base Template (templates/base.html):**

The navigation bar now dynamically shows management options:

**For PE Admins:**
- Dashboard
- Trends
- All Companies
- **Manage Users** ← NEW

**For Company Admins:**
- Dashboard
- Trends
- **Manage Users** ← NEW

**For Regular Users:**
- Dashboard
- Trends

## Implementation Files

### Backend Files
- `/Users/chadbernick/AI/AI_readiness/app.py` - Enhanced with user management routes

### Template Files
- `/templates/admin/users.html` - PE Admin user management
- `/templates/admin/invite_user.html` - PE Admin invitation form
- `/templates/company/users.html` - Company Admin user management
- `/templates/company/invite_user.html` - Company Admin invitation form
- `/templates/accept_invitation.html` - Public invitation acceptance
- `/templates/unauthorized.html` - Access denied page
- `/templates/invitations.html` - View sent invitations
- `/templates/base.html` - Updated with role-based navigation

### Test Files
- `/test_user_management.py` - Complete test suite

## Email Integration (Future)

Currently, invitations are logged to console. To integrate real email:

**Replace this function in app.py:**
```python
def send_invitation_email(email, token, inviter_name, company_name):
    """Send invitation email"""
    invite_url = url_for('accept_invitation', token=token, _external=True)

    # TODO: Implement with your email service
    # Example with SendGrid, AWS SES, or SMTP

    # For now, log to console
    print(f"INVITATION: {email} invited by {inviter_name}")
    print(f"URL: {invite_url}")

    return invite_url
```

**Recommended Email Services:**
- SendGrid (simple API)
- AWS SES (scalable, cost-effective)
- Mailgun (developer-friendly)
- SMTP (self-hosted)

## Best Practices

### Invitation Management
- Set reasonable expiration times (7 days default)
- Clean up expired invitations periodically
- Provide resend invitation functionality
- Track invitation acceptance rates

### User Management
- Disable accounts rather than delete (preserves data)
- Use delete only for spam or test accounts
- Require confirmation for destructive actions
- Audit user management actions

### Security
- Never share invitation links publicly
- Use HTTPS in production
- Rotate session keys regularly
- Implement rate limiting on invitation creation
- Consider 2FA for admin accounts

## Troubleshooting

### Issue: Cannot access /admin/users
**Solution:** Ensure your user has system_role='pe_admin' in database

### Issue: Invitation link shows "Invalid invitation"
**Solution:** Check if invitation is pending and not expired in database

### Issue: User can't login after accepting invitation
**Solution:** Verify user status='active' in database

### Issue: Navigation not showing "Manage Users"
**Solution:** Ensure session['system_role'] is set correctly in login route

## Support

For questions or issues:
1. Check test accounts are created: `python3 test_user_management.py`
2. Verify database schema is up to date
3. Check Flask console for error messages
4. Review invitation status in database

---

**System Status:** ✅ Fully Implemented and Tested

**Version:** 1.0.0

**Last Updated:** 2025-11-30
