-- ============================================================================
--  setup.sql  -  Supabase setup for the README Generator login
-- ----------------------------------------------------------------------------
--  Run this ONCE in the Supabase dashboard:
--    Dashboard -> SQL Editor -> New query -> paste this -> Run
--
--  Why this is needed
--  ------------------
--  The `public.users` table already has Row Level Security enabled, so the
--  browser's anon key cannot INSERT into it directly (PostgREST returns
--  "new row violates row-level security policy"). Instead of opening the
--  table up to the browser, this script adds two small database functions
--  that the app calls:
--
--    register_user(email, password)  -> creates the account
--    login_user(email, password)     -> checks the password, returns the id
--
--  The password is hashed with bcrypt (pgcrypto) inside the database, so the
--  table never stores a readable password. The functions are the only thing
--  the browser can reach, and they never hand the password hash back.
-- ============================================================================


-- ---------------------------------------------------------------------------
--  1. pgcrypto gives us bcrypt via crypt() / gen_salt()
-- ---------------------------------------------------------------------------
create schema if not exists extensions;
create extension if not exists pgcrypto with schema extensions;


-- ---------------------------------------------------------------------------
--  2. The users table (same structure you specified)
-- ---------------------------------------------------------------------------
create table if not exists public.users (
    id       bigint generated always as identity primary key,
    email    varchar(255) unique not null,
    password varchar(255) not null          -- stores a bcrypt hash, not the password
);


-- ---------------------------------------------------------------------------
--  3. register_user - creates an account
--     Returns: { user_id, user_email }
--
--     The result types below are written to match the table exactly
--     (id is bigint, email is varchar(255)). Postgres insists that the
--     types a function returns match its declared result type exactly -
--     a varchar(255) result declared as text fails with
--     "structure of query does not match function result type".
--
--     The DROP statements matter: Postgres cannot change the return type
--     of an existing function, so the functions are always dropped and
--     recreated rather than replaced.
-- ---------------------------------------------------------------------------
drop function if exists public.register_user(text, text);
drop function if exists public.login_user(text, text);

create function public.register_user(p_email text, p_password text)
returns table (user_id bigint, user_email varchar(255))
language plpgsql
security definer
set search_path = public, extensions
as $$
begin
    if p_email is null or btrim(p_email) = '' then
        raise exception 'Please enter a valid email address.' using errcode = '22023';
    end if;

    if p_password is null or length(p_password) < 6 then
        raise exception 'Password must be at least 6 characters long.' using errcode = '22023';
    end if;

    return query
        insert into public.users as u (email, password)
        values (
            lower(btrim(p_email)),
            extensions.crypt(p_password, extensions.gen_salt('bf', 10))
        )
        returning u.id, u.email;
exception
    when unique_violation then
        raise exception 'An account with this email already exists.' using errcode = '22023';
end;
$$;


-- ---------------------------------------------------------------------------
--  4. login_user - checks the password against the stored bcrypt hash
--     Returns one row on success, no rows when the email/password do not match.
-- ---------------------------------------------------------------------------
create function public.login_user(p_email text, p_password text)
returns table (user_id bigint, user_email varchar(255))
language plpgsql
security definer
set search_path = public, extensions
as $$
begin
    return query
        select u.id, u.email
        from public.users u
        where u.email = lower(btrim(p_email))
          and u.password = extensions.crypt(p_password, u.password);
end;
$$;


-- ---------------------------------------------------------------------------
--  5. Allow the browser (anon key) to call just these two functions
-- ---------------------------------------------------------------------------
grant execute on function public.register_user(text, text) to anon, authenticated;
grant execute on function public.login_user(text, text)    to anon, authenticated;


-- ---------------------------------------------------------------------------
--  6. Lock the table down: the browser may not read or write it directly.
--     (It can only go through the two functions above.)
-- ---------------------------------------------------------------------------
revoke select, insert, update, delete on table public.users from anon, authenticated;


-- ---------------------------------------------------------------------------
--  7. Tell PostgREST to reload its schema so the new functions are found
--     straight away - no waiting for the cache to expire.
-- ---------------------------------------------------------------------------
notify pgrst, 'reload schema';
