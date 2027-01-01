// Inactive, disposable-project authentication probe. Not imported by the public site.
// Pass the official @supabase/supabase-js createClient function; no CDN scripts.
export function pilotConfig(url, key, acknowledgement) {
  if (acknowledgement !== 'DISPOSABLE_TEST_PROJECT') throw new Error('Disposable pilot acknowledgement required');
  let project;
  try { project = new URL(url); } catch { throw new Error('Invalid project URL'); }
  if (!/^https:\/\/[a-z0-9]{20}\.supabase\.co\/?$/.test(url) ||
      project.protocol !== 'https:' || project.username || project.password) {
    throw new Error('Use the exact hosted Supabase test project URL');
  }
  if (typeof key !== 'string' || !/^sb_publishable_[A-Za-z0-9_-]+$/.test(key)) {
    throw new Error('Use a publishable key only; secret and legacy keys are rejected');
  }
  return Object.freeze({ url: project.origin, key, acknowledgement });
}

export function createPilotClient(createClient, config) {
  if (typeof createClient !== 'function') throw new Error('Official SDK client factory required');
  const approved = pilotConfig(config?.url, config?.key, config?.acknowledgement);
  const client = createClient(approved.url, approved.key, {
    auth: { persistSession: false, autoRefreshToken: false, detectSessionInUrl: false }
  });

  // One attempt per client. A failed verification cannot leave a reusable
  // authenticated object exposed to callers. Only the read-only result escapes.
  let used = false;
  return Object.freeze({
    async inspectOwnBackup({ email, password }) {
      if (used) throw new Error('Create a fresh pilot client for each attempt');
      used = true;
      if (typeof email !== 'string' || !email.includes('@') ||
          typeof password !== 'string' || password.length === 0) {
        throw new Error('Synthetic test credentials required');
      }
      let signedIn = false;
      try {
        const result = await client.auth.signInWithPassword({ email, password });
        if (result.error || !result.data?.user?.id || !result.data?.session) {
          throw new Error('Pilot sign-in failed');
        }
        signedIn = true;
        const verified = await client.auth.getUser();
        if (verified.error || verified.data?.user?.id !== result.data.user.id) {
          throw new Error('Server identity verification failed');
        }
        // Explicitly filter to the verified user; RLS independently enforces ownership.
        // The pilot never selects, uploads, overwrites, or deletes a backup payload.
        const read = await client.from('govprep_learner_backups')
          .select('format_version,updated_at')
          .eq('user_id', verified.data.user.id).maybeSingle();
        if (read.error) throw new Error('Backup metadata check failed');
        if (read.data && (read.data.format_version !== 1 ||
            !Number.isFinite(Date.parse(read.data.updated_at)))) {
          throw new Error('Unexpected backup metadata');
        }
        return Object.freeze({ authenticated: true, backupExists: Boolean(read.data) });
      } finally {
        // If the SDK leaves the session in memory after sign-out fails, the
        // one-use client stays inaccessible; never print identity or tokens.
        if (signedIn) {
          const out = await client.auth.signOut({ scope: 'local' });
          if (out.error) throw new Error('Pilot sign-out could not be confirmed');
        }
      }
    }
  });
}
