-- V2 Schema Updates
-- Add theme preference to users table

-- Add theme column (default to 'dark' for new modern UI)
ALTER TABLE users ADD COLUMN theme TEXT DEFAULT 'dark' CHECK(theme IN ('light', 'dark'));

-- Update existing users to dark theme
UPDATE users SET theme = 'dark' WHERE theme IS NULL;
