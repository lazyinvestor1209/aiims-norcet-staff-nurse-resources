import {rankedClient, rankedConfigured} from './ranked-client.js';

import {competitionState,canStartCompetition,competitionLabel,competitionCountdown,formatCompetitionCountdown} from './ranked-competition.js';

export function mountRanked(root, {configured = rankedConfigured, connectClient = rankedClient} = {}) {
  let active = true;
  let timer;
  let client;
  let view;
  let notice;
  let busy = false;
  let profile;
  let mock;
  let selectedMockId = 'cgl-foundation-v1';
  let competitions = [];
  let competitionFilter = 'all';
  const mockArgs = () => ({p_mock:selectedMockId});

  function append(parent, tag, label) {
    const element = document.createElement(tag);
    if (label !== undefined) element.textContent = label;
    parent.append(element);
    return element;
  }

  function button(parent, label, action) {
    const control = append(parent, 'button', label);
    control.type = 'button';
    control.onclick = action;
    return control;
  }

  function field(form, label, type, autocomplete) {
    const wrap = append(form, 'label', label);
    const input = append(wrap, 'input');
    input.type = type;
    if (autocomplete) input.autocomplete = autocomplete;
    input.required = true;
    return input;
  }

  function page() {
    clearInterval(timer);
    root.replaceChildren();
    append(root, 'h1', 'Ranked mock');
    notice = append(root, 'p');
    notice.setAttribute('role', 'status');
    view = append(root, 'div');
  }

  async function unwrap(request) {
    const {data, error} = await request;
    if (error) throw error;
    return data;
  }

  const rpc = (name, args) => unwrap(client.rpc('govprep_' + name, args));

  async function action(work) {
    if (!active || busy) return;
    busy = true;
    if (notice) notice.textContent = '';
    try {
      await work();
    } catch (error) {
      if (active) notice.textContent = error.message || 'Request failed. Please try again.';
    } finally {
      busy = false;
    }
  }

  function signIn(signup = false) {
    page();
    const form = append(view, 'form');
    form.className = 'card';
    append(form, 'h2', signup ? 'Create your account' : 'Sign in with email');
    const email = field(form, 'Email', 'email', 'email');
    const password = field(form, 'Password', 'password', signup ? 'new-password' : 'current-password');
    if (signup) password.minLength = 8;
    const submit = append(form, 'button', signup ? 'Create account' : 'Sign in');
    submit.type = 'submit';
    button(form, signup ? 'Use an existing account' : 'Create an account', () => signIn(!signup));
    form.onsubmit = event => {
      event.preventDefault();
      action(async () => {
        const credentials = {email: email.value.trim(), password: password.value};
        const auth = signup
          ? await unwrap(client.auth.signUp({
              ...credentials,
              options: {emailRedirectTo: location.origin + location.pathname + '?view=ranked'}
            }))
          : await unwrap(client.auth.signInWithPassword(credentials));
        if (!active) return;
        if (auth.session) await loadAccount();
        else {
          signIn();
          notice.textContent = 'Check your email to confirm your account, then sign in.';
        }
      });
    };
  }

  async function loadAccount(requestedId = selectedMockId) {
    const [nextProfile, nextCompetitions] = await Promise.all([rpc('profile'), rpc('competitions',{p_limit:50})]);
    if (!active) return;
    const nextId = nextCompetitions.some(item=>item.mock_id===requestedId)
      ? requestedId : nextCompetitions[0]?.mock_id ?? 'cgl-foundation-v1';
    const requestStartedAt=performance.now();
    const nextMock = nextCompetitions.length ? await rpc('mock',{p_mock:nextId}) : null;
    const receivedAt=performance.now();
    if (!active) return;
    // Keep the visible card and RPC target consistent when a selection request fails.
    profile = nextProfile;
    competitions = nextCompetitions;
    selectedMockId = nextId;
    mock = nextMock;
    page();
    button(view, 'Sign out', () => action(async () => {
      await unwrap(client.auth.signOut({scope: 'local'}));
      selectedMockId='cgl-foundation-v1';
      competitions=[];
      competitionFilter='all';
      mock=null;
      if (active) signIn();
    }));
    if (!mock) { append(view,'p','No ranked competitions available yet.'); button(view,'Refresh competitions',()=>action(loadAccount)); return; }
    if (!mock.questions) {
      const listing=append(view,'section');
      listing.className='card';
      append(listing,'h2','Ranked competitions');
      append(listing,'p','Schedule times use your device timezone. Entry and results are enforced by the server.');
      const filterLabel=append(listing,'label','Competition status');
      const filter=append(filterLabel,'select');
      const states=['all','open','upcoming','awaiting_release','released','on_demand','unavailable'];
      for(const status of states){
        const option=append(filter,'option',status==='all'?'All competitions':competitionLabel(status));
        option.value=status;
        option.selected=status===competitionFilter;
      }
      const count=append(listing,'p');
      count.setAttribute('role','status');
      const label=append(listing,'label','Select competition');
      const picker=append(label,'select');
      const renderOptions=()=>{
        const matches=competitions.filter(item=>competitionFilter==='all'||item.state===competitionFilter);
        picker.replaceChildren();
        const selected=competitions.find(item=>item.mock_id===selectedMockId);
        if(selected&&!matches.includes(selected)){
          const option=append(picker,'option',selected.title+' · current selection (outside filter)');
          option.value=selected.mock_id;
        }
        for(const item of matches){
          const option=append(picker,'option',item.title+' · '+competitionLabel(item.state));
          option.value=item.mock_id;
        }
        picker.value=selectedMockId;
        count.textContent=matches.length+' matching of '+competitions.length+' loaded competitions. Status is from the last server refresh.';
      };
      filter.onchange=()=>{competitionFilter=filter.value;renderOptions();};
      renderOptions();
      picker.onchange=()=>action(async()=>{try{await loadAccount(picker.value);}finally{if(picker.isConnected)picker.value=selectedMockId;}});
      button(listing,'Refresh competitions',()=>action(loadAccount));
      const form = append(view, 'form');
      form.className = 'card';
      const name = field(form, 'Name shown on the leaderboard', 'text', 'nickname');
      name.minLength = 2;
      name.maxLength = 40;
      name.value = profile || '';
      const save = append(form, 'button', 'Save display name');
      save.type = 'submit';
      form.onsubmit = event => {
        event.preventDefault();
        action(async () => {
          await rpc('profile', {p_name: name.value});
          await loadAccount();
        });
      };
    }

    const card = append(view, 'section');
    card.className = 'card';
    append(card, 'h2', mock.title);
    append(card, 'p', mock.question_count + ' questions · ' + mock.duration_seconds / 60
      + ' minutes · +' + mock.correct_mark + ' correct · −' + mock.penalty + ' incorrect · 0 skipped');
    const state=competitionState(mock);
    append(card,'p',competitionLabel(state));
    if(mock.opens_at){
      for(const [label,value] of [['Entry opens',mock.opens_at],['Entry closes',mock.closes_at],['Results release',mock.result_release_at]])append(card,'p',label+': '+new Date(value).toLocaleString());
      append(card,'p','Late entry may shorten your available time.');
    }
    if (mock.questions) {
      showAttempt(card);
      button(card, 'Refresh saved attempt', () => action(loadAccount));
      return;
    }
    if (mock.result) {
      const result = mock.result;
      append(card, 'h3', 'Score ' + result.score + ' / ' + result.max_score);
      append(card, 'p', result.correct + ' correct · ' + result.incorrect + ' incorrect · '
        + result.unanswered + ' unanswered');
    } else if (mock.result_pending) {
      append(card,'p','Your attempt is complete. Results will be available after the scheduled release.');
    } else if (canStartCompetition(mock,profile)) {
      const startButton=button(card, 'Start ranked attempt', () => action(async () => {
        // A suspended tab may miss its interval tick. Recheck at the point of entry.
        if(state==='open'&&competitionCountdown(mock,Math.max(0,performance.now()-requestStartedAt))?.state!=='open'){
          startButton.disabled=true;
          notice.textContent='Schedule boundary reached. Refresh competitions for the latest server status.';
          return;
        }
        await rpc('mock', {...mockArgs(), p_start: true});
        await loadAccount();
      }));
      startButton.dataset.rankedStart='true';
    } else {
      append(card,'p',profile?'Entry is not available for this competition. Refresh to check its status.':'Save your display name to start.');
    }

    const initialCountdown=competitionCountdown(mock);
    if(initialCountdown){
      const countdown=append(card,'p');
      countdown.setAttribute('role','timer');
      const labels={upcoming:'Entry opens in',open:'Entry closes in',awaiting_release:'Results release in'};
      const updateSchedule=()=>{
        const remaining=competitionCountdown(mock,Math.max(0,performance.now()-receivedAt));
        if(!remaining||remaining.state!==state||(state==='open'&&competitionCountdown(mock,Math.max(0,performance.now()-requestStartedAt))?.state!=='open')){
          clearInterval(timer);
          countdown.textContent='Schedule boundary reached. Refresh competitions for the latest server status.';
          const start=card.querySelector('[data-ranked-start]');
          if(start)start.disabled=true;
          return;
        }
        countdown.textContent=labels[remaining.state]+': '+formatCompetitionCountdown(remaining.seconds);
      };
      timer=setInterval(updateSchedule,250);
      updateSchedule();
    }
    const history = append(view, 'section');
    append(history, 'h2', 'Your ranked history');
    append(history, 'p', 'Server-scored results for your account. Rankings are provisional and reflect completed attempts for each mock, not national ranks.');
    try {
      const entries = await rpc('ranked_history', {p_limit:20});
      if (!active) return;
      if (!entries.length) append(history, 'p', 'No completed ranked attempts yet.');
      for (const entry of entries) {
        const item = append(history, 'article');
        item.className = 'card';
        append(item, 'h3', entry.title);
        append(item, 'p', new Date(entry.completed_at).toLocaleString());
        append(item, 'p', 'Score ' + entry.score + ' / ' + entry.max_score);
        append(item, 'p', entry.correct + ' correct · ' + entry.incorrect + ' incorrect · ' + entry.unanswered + ' skipped');
        append(item, 'p', 'Rank ' + entry.place + ' of ' + entry.cohort_size + ' completed attempts · ' + entry.percentile + '% percentile');
      }
    } catch {
      if (!active) return;
      append(history, 'p', 'Ranked history is temporarily unavailable. Your submitted attempts are still saved on the server.');
    }

    const leaderboard = append(view, 'section');
    append(leaderboard, 'h2', 'Leaderboard');
    if (['upcoming','open','awaiting_release','unavailable'].includes(state)) {
      append(leaderboard,'p','Scheduled rankings are available after results release.');
      return;
    }
    const rows = await rpc('leaderboard', mockArgs());
    if (!active) return;
    if (!rows.length) {
      append(leaderboard, 'p', 'No completed attempts yet.');
      return;
    }
    const wrap = append(leaderboard, 'div');
    wrap.className = 'tablewrap';
    const table = append(wrap, 'table');
    const head = append(append(table, 'thead'), 'tr');
    for (const label of ['Rank', 'Name', 'Score', 'Percentile']) append(head, 'th', label);
    const body = append(table, 'tbody');
    for (const row of rows) {
      const tr = append(body, 'tr');
      append(tr, 'td', row.place);
      append(tr, 'td', row.display_name + (row.own_result ? ' (you)' : ''));
      append(tr, 'td', row.score);
      append(tr, 'td', row.percentile + '%');
    }
  }

  function showAttempt(card) {
    const countdown = append(card, 'strong');
    const deadline = performance.now() + Date.parse(mock.deadline) - Date.parse(mock.server_now);
    const controls = [];
    for (const question of mock.questions) {
      const group = append(card, 'fieldset');
      group.className = 'options';
      append(group, 'legend', question.position + '. ' + question.prompt);
      const radios = question.choices.map((choice, index) => {
        const label = append(group, 'label');
        label.className = 'option';
        const input = append(label, 'input');
        input.type = 'radio';
        input.name = 'ranked-' + question.position;
        input.checked = index === question.selected;
        append(label, 'span', choice);
        return input;
      });
      const persist = async choice => {
        try {
          if (busy) return;
          for (const control of controls) control.disabled = true;
          await action(async () => {
            await rpc('record', {...mockArgs(), p_position: question.position, p_choice: choice});
            question.selected = choice;
          });
        } finally {
          if (!active || !card.isConnected) return;
          for (const [index, input] of radios.entries()) input.checked = index === question.selected;
          for (const control of controls) control.disabled = performance.now() >= deadline;
        }
      };
      radios.forEach((input, index) => {
        input.onchange = () => persist(index);
      });
      controls.push(...radios, button(group, 'Clear answer', () => persist(null)));
    }

    const submit = () => action(async () => {
      await rpc('record', {...mockArgs(), p_submit: true});
      await loadAccount();
    });
    const finish = button(card, 'Submit ranked attempt', () => {
      if (confirm('Submit this ranked attempt?')) submit();
    });
    controls.push(finish);
    const update = () => {
      const seconds = Math.max(0, Math.ceil((deadline - performance.now()) / 1000));
      countdown.textContent = Math.floor(seconds / 60) + ':' + String(seconds % 60).padStart(2, '0');
      if (!seconds) {
        for (const control of controls) control.disabled = true;
        if (!busy) {
          clearInterval(timer);
          finish.textContent = 'View results';
          finish.disabled = false;
          finish.onclick = submit;
          submit();
        }
      }
    };
    timer = setInterval(update, 250);
    update();
  }

  page();
  if (!configured) {
    notice.textContent = 'Ranked mocks will be available when account setup is complete.';
  } else {
    const connect = () => action(async () => {
      client = await connectClient();
      const {session} = await unwrap(client.auth.getSession());
      if (!active) return;
      if (session) await loadAccount();
      else signIn();
    });
    button(view, 'Connect to GovPrep', connect);
    connect();
  }

  return () => {
    active = false;
    clearInterval(timer);
  };
}
