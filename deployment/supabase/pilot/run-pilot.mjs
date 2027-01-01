// Run only in an owner-approved disposable Supabase test project.
// Install the official SDK in a separate scratch directory; see README.
import { createClient } from '@supabase/supabase-js';
import { createPilotClient, pilotConfig } from './auth-pilot.mjs';

try {
  const config=pilotConfig(process.env.GOVPREP_SUPABASE_URL,
    process.env.GOVPREP_SUPABASE_PUBLISHABLE_KEY,process.env.GOVPREP_PILOT_ACK);
  const result=await createPilotClient(createClient,config).inspectOwnBackup({
    email:process.env.GOVPREP_TEST_EMAIL,
    password:process.env.GOVPREP_TEST_PASSWORD
  });
  console.log(JSON.stringify(result));
} catch {
  // Never log SDK errors, request URLs, email addresses, passwords or tokens.
  console.error('Pilot failed. Verify the test project, test account, schema and connectivity.');
  process.exitCode=1;
}
