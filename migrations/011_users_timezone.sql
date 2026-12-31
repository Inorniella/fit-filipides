-- 011: users.timezone, read by coach.log_manual_session (migration 010) but never created by 000,
-- so `log-session` failed on fresh installs. Idempotent: databases that already have it do not change.
ALTER TABLE users ADD COLUMN IF NOT EXISTS timezone TEXT;

COMMENT ON COLUMN users.timezone IS
    'IANA zone, e.g. Atlantic/Canary. Used for the default start time of log-session; NULL = Europe/Madrid.';
