import {supabaseUrl, supabasePublishableKey} from './ranked-config.js';

export const rankedConfigured = /^https:\/\/[a-z0-9-]+\.supabase\.co\/?$/.test(supabaseUrl)
  && /^sb_publishable_[A-Za-z0-9_-]+$/.test(supabasePublishableKey);

let clientPromise;

export function rankedClient() {
  if (!rankedConfigured) throw new Error('Supabase has not been configured.');
  clientPromise ??= new Promise((resolve, reject) => {
    const script = document.createElement('script');
    script.src = 'https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2';
    script.onload = () => {
      try {
        resolve(window.supabase.createClient(supabaseUrl, supabasePublishableKey));
      } catch (error) {
        reject(error);
      }
    };
    script.onerror = () => {
      script.remove();
      reject(new Error('Could not load account services. Try again.'));
    };
    document.head.append(script);
  }).catch(error => {
    clientPromise = undefined;
    throw error;
  });
  return clientPromise;
}
