-- README Generator Database Schema for Supabase PostgreSQL

CREATE TABLE IF NOT EXISTS profiles (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    github_username VARCHAR(255) DEFAULT '',
    name VARCHAR(255) DEFAULT '',
    profile_image TEXT DEFAULT '',
    title VARCHAR(255) DEFAULT '',
    location VARCHAR(255) DEFAULT '',
    current_work VARCHAR(255) DEFAULT '',
    portfolio TEXT DEFAULT '',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS about_data (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    profile_id UUID NOT NULL REFERENCES profiles(id) ON DELETE CASCADE,
    bio TEXT DEFAULT '',
    currently_learning TEXT DEFAULT '',
    currently_working_on TEXT DEFAULT '',
    looking_for TEXT DEFAULT '',
    interests TEXT DEFAULT '',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS social_links (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    profile_id UUID NOT NULL REFERENCES profiles(id) ON DELETE CASCADE,
    github VARCHAR(255) DEFAULT '',
    linkedin VARCHAR(255) DEFAULT '',
    instagram VARCHAR(255) DEFAULT '',
    twitter VARCHAR(255) DEFAULT '',
    portfolio TEXT DEFAULT '',
    email VARCHAR(255) DEFAULT '',
    youtube VARCHAR(255) DEFAULT '',
    discord VARCHAR(255) DEFAULT '',
    leetcode VARCHAR(255) DEFAULT '',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Databases provisioned before the social platform swap keep their original
-- column set, because the table above is only ever created with
-- IF NOT EXISTS. The ADDs are no-ops on a fresh database; the DROPs retire
-- the two columns the app no longer reads or writes.
ALTER TABLE social_links ADD COLUMN IF NOT EXISTS discord VARCHAR(255) DEFAULT '';
ALTER TABLE social_links ADD COLUMN IF NOT EXISTS leetcode VARCHAR(255) DEFAULT '';
ALTER TABLE social_links DROP COLUMN IF EXISTS devto;
ALTER TABLE social_links DROP COLUMN IF EXISTS medium;

CREATE TABLE IF NOT EXISTS tech_stacks (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    profile_id UUID NOT NULL REFERENCES profiles(id) ON DELETE CASCADE,
    category VARCHAR(100) NOT NULL,
    technology VARCHAR(255) NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS github_settings (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    profile_id UUID NOT NULL REFERENCES profiles(id) ON DELETE CASCADE,
    show_stats BOOLEAN DEFAULT true,
    show_top_languages BOOLEAN DEFAULT true,
    show_streak BOOLEAN DEFAULT true,
    show_profile_views BOOLEAN DEFAULT false,
    show_contribution_graph BOOLEAN DEFAULT false,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS projects (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    profile_id UUID NOT NULL REFERENCES profiles(id) ON DELETE CASCADE,
    name VARCHAR(255) NOT NULL DEFAULT '',
    description TEXT DEFAULT '',
    technologies TEXT DEFAULT '',
    github_url TEXT DEFAULT '',
    live_url TEXT DEFAULT '',
    display_order INTEGER DEFAULT 0,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS education (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    profile_id UUID NOT NULL REFERENCES profiles(id) ON DELETE CASCADE,
    institution VARCHAR(255) DEFAULT '',
    degree VARCHAR(255) DEFAULT '',
    field VARCHAR(255) DEFAULT '',
    year VARCHAR(100) DEFAULT '',
    description TEXT DEFAULT '',
    display_order INTEGER DEFAULT 0,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS experience (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    profile_id UUID NOT NULL REFERENCES profiles(id) ON DELETE CASCADE,
    company VARCHAR(255) DEFAULT '',
    role VARCHAR(255) DEFAULT '',
    duration VARCHAR(255) DEFAULT '',
    description TEXT DEFAULT '',
    technologies TEXT DEFAULT '',
    display_order INTEGER DEFAULT 0,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS achievements (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    profile_id UUID NOT NULL REFERENCES profiles(id) ON DELETE CASCADE,
    title VARCHAR(255) DEFAULT '',
    description TEXT DEFAULT '',
    link TEXT DEFAULT '',
    display_order INTEGER DEFAULT 0,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS custom_sections (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    profile_id UUID NOT NULL REFERENCES profiles(id) ON DELETE CASCADE,
    title VARCHAR(255) DEFAULT '',
    content TEXT DEFAULT '',
    display_order INTEGER DEFAULT 0,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Indexes for performance
CREATE INDEX IF NOT EXISTS idx_profiles_github_username ON profiles(github_username);
CREATE INDEX IF NOT EXISTS idx_about_profile_id ON about_data(profile_id);
CREATE INDEX IF NOT EXISTS idx_social_profile_id ON social_links(profile_id);
CREATE INDEX IF NOT EXISTS idx_tech_profile_id ON tech_stacks(profile_id);
CREATE INDEX IF NOT EXISTS idx_github_settings_profile_id ON github_settings(profile_id);
CREATE INDEX IF NOT EXISTS idx_projects_profile_id ON projects(profile_id);
CREATE INDEX IF NOT EXISTS idx_education_profile_id ON education(profile_id);
CREATE INDEX IF NOT EXISTS idx_experience_profile_id ON experience(profile_id);
CREATE INDEX IF NOT EXISTS idx_achievements_profile_id ON achievements(profile_id);
CREATE INDEX IF NOT EXISTS idx_custom_sections_profile_id ON custom_sections(profile_id);
