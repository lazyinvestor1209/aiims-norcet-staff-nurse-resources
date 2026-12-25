// Display helpers only. All ranked entry and scoring permissions remain server-side.
export function competitionState(mock) {
  const now=Date.parse(mock.server_now);
  if(mock.opens_at==null&&mock.closes_at==null&&mock.result_release_at==null)return 'on_demand';
  const opens=Date.parse(mock.opens_at),closes=Date.parse(mock.closes_at),release=Date.parse(mock.result_release_at);
  if(![now,opens,closes,release].every(Number.isFinite)||opens>=closes||closes>release)return 'unavailable';
  return now<opens?'upcoming':now<closes?'open':now<release?'awaiting_release':'released';
}
export function canStartCompetition(mock,hasProfile) {
  return Boolean(hasProfile)&&!mock.questions&&!mock.result&&!mock.result_pending&&['on_demand','open'].includes(competitionState(mock));
}
export function competitionLabel(state) {
  return ({on_demand:'On demand',upcoming:'Upcoming',open:'Open for entry',awaiting_release:'Results awaiting release',released:'Results released',unavailable:'Schedule unavailable'})[state]||'Schedule unavailable';
}

// Elapsed milliseconds are supplied by performance.now(), never the device wall clock.
export function competitionCountdown(mock,elapsedMs=0) {
  const server=Date.parse(mock.server_now);
  if(!Number.isFinite(server)||!Number.isFinite(elapsedMs)||elapsedMs<0)return null;
  const now=server+elapsedMs;
  if(!Number.isFinite(now)||Math.abs(now)>8640000000000000)return null;
  const state=competitionState({...mock,server_now:new Date(now).toISOString()});
  const target=({upcoming:mock.opens_at,open:mock.closes_at,awaiting_release:mock.result_release_at})[state];
  if(!target)return null;
  return {state,seconds:Math.max(0,Math.ceil((Date.parse(target)-now)/1000))};
}
export function formatCompetitionCountdown(seconds){
  const d=Math.floor(seconds/86400),h=Math.floor(seconds%86400/3600),m=Math.floor(seconds%3600/60),s=seconds%60;
  return (d?d+'d ':'')+[h,m,s].map(n=>String(n).padStart(2,'0')).join(':');
}
