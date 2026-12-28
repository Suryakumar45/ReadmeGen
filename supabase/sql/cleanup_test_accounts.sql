/* ------------------------------------------------------------------
   Removes the accounts that were created by the automated test runs.

   Run this once in the Supabase SQL Editor. It only touches test
   addresses; accounts you created yourself are left alone.

   After running it you can check with:
       select id, email, created_at from public.users order by id;
   ------------------------------------------------------------------ */

-- 1. Show what is there now.
select id, email, created_at
from public.users
order by id;

-- 2. Delete the test accounts.
delete from public.users
where email like 'live.test%@example.com'          -- the live browser test
   or email like 'desktop.test%@example.com'        -- the desktop app test
   or email like 'probe.auth.%@example.com'         -- the GoTrue probe
   or email like 'probe_%@example.com'              -- the table probe
   or email like 's%@example.com'                   -- the insert probe
   or email in (
        'probe-check@example.com',
        'supabase.user@example.com',
        'tester@example.com',
        'formsignup@example.com',
        'mismatch@example.com'
   )
   or email ~ '^x[0-9]+@example\.com$';             -- an old mock test row

-- 3. Show what is left: only your own accounts should remain.
select id, email, created_at
from public.users
order by id;
