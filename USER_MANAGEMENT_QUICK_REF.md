# User Management - Quick Reference Card

## Test Accounts (Password: `password123`)

| Email | Role | Access Level |
|-------|------|--------------|
| `pe.admin@cterminal.com` | PE Admin | Full system access |
| `company.admin@testcompany.com` | Company Admin | Test Company only |
| `user@testcompany.com` | User | Standard features |
| `disabled.user@testcompany.com` | Disabled | Cannot login |

## Quick Access URLs

| Role | User Management URL |
|------|-------------------|
| PE Admin | http://localhost:8080/admin/users |
| Company Admin | http://localhost:8080/company/users |

## Role Capabilities Matrix

| Capability | PE Admin | Company Admin | User |
|-----------|----------|---------------|------|
| View all companies | ✅ | ❌ | ❌ |
| Manage all users | ✅ | ❌ | ❌ |
| Invite PE Admins | ✅ | ❌ | ❌ |
| Invite Company Admins | ✅ | ✅* | ❌ |
| Invite Users | ✅ | ✅ | ❌ |
| Delete users | ✅ | ❌ | ❌ |
| Disable users | ✅ | ✅* | ❌ |
| View own company | ✅ | ✅ | ✅ |
| Take assessments | ✅ | ✅ | ✅ |

*Within their company only

## Common Tasks

### Invite a New User (PE Admin)
```
1. Login as PE Admin
2. Navigate to "Manage Users" in nav bar
3. Click "Invite User" button
4. Fill in email, select company, choose roles
5. Click "Send Invitation"
6. Copy invitation URL from console
7. Share URL with new user
```

### Invite a New User (Company Admin)
```
1. Login as Company Admin
2. Navigate to "Manage Users" in nav bar
3. Click "Invite User" button
4. Fill in email, choose role
5. Click "Send Invitation"
6. Copy invitation URL from console
7. Share URL with new user
```

### Accept an Invitation
```
1. Receive invitation link
2. Click link (opens /invite/accept/TOKEN)
3. Fill in first name, last name
4. Create password (min 8 chars)
5. Confirm password
6. Accept terms
7. Click "Create Account & Get Started"
8. Login with new credentials
```

### Disable a User
```
1. Navigate to user management page
2. Find user in table
3. Click "Disable" button
4. Confirm action
5. User can no longer login
```

### Re-enable a User
```
1. Navigate to user management page
2. Filter by Status: "Disabled"
3. Find user in table
4. Click "Enable" button
5. User can now login again
```

## Status Badges

| Badge | Color | Meaning |
|-------|-------|---------|
| ACTIVE | 🟢 Green | User can login |
| DISABLED | 🔴 Red | User cannot login |
| PENDING | 🟡 Yellow | Invitation not yet accepted |

## System Roles

| Role | Badge Color | Description |
|------|------------|-------------|
| PE Admin | 🌸 Pink | Full system access |
| Company Admin | 🔵 Cyan | Company-level management |
| User | 🟣 Purple | Standard user |

## Assessment Roles

- **Builder** - Technical implementation
- **Business User** - Business application
- **Manager** - Leadership and strategy

## Keyboard Shortcuts

| Action | Shortcut |
|--------|----------|
| Search users | `/` (when on user page) |
| New invitation | `n` (when on user page) |
| Go to dashboard | `g` then `d` |

## Security Notes

⚠️ **Important:**
- Invitation links expire after 7 days
- Disabled accounts cannot login
- You cannot disable your own account
- Deleting users is permanent (use disable instead)
- PE Admins are hidden from Company Admin view

## Testing

```bash
# Run test suite
python3 test_user_management.py

# Start application
python3 app.py

# Visit in browser
http://localhost:8080
```

## Support Queries

### Check User Role
```sql
SELECT email, system_role, status FROM users WHERE email = 'user@example.com';
```

### Check Pending Invitations
```sql
SELECT email, status, expires_at FROM invitations WHERE status = 'pending';
```

### Find Disabled Users
```sql
SELECT email, system_role FROM users WHERE status = 'disabled';
```

## Emergency Access

If locked out, manually update database:

```sql
-- Promote user to PE Admin
UPDATE users SET system_role = 'pe_admin', status = 'active'
WHERE email = 'your.email@company.com';
```

---

**Quick Start:** Login as `pe.admin@cterminal.com` / `password123`
