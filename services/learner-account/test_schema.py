"""Offline real SQLite schema and isolation proof (not a Cloudflare D1 claim)."""
import sqlite3
from pathlib import Path
def main():
    db=sqlite3.connect(':memory:')
    db.executescript(Path(__file__).with_name('001.sql').read_text())
    assert db.execute('PRAGMA foreign_keys').fetchone()==(1,)
    create='INSERT INTO learner_users (id,google_sub,email,name,created_at) VALUES (?,?,?,?,?)'
    db.execute(create,('a','google-a','synthetic-a@example.invalid',None,100))
    db.execute(create,('b','google-b','synthetic-b@example.invalid',None,100))
    for token,uid,expiry in [('hash-a','a',900),('hash-old','a',101),('hash-b','b',900)]:
        db.execute('INSERT INTO learner_sessions VALUES (?,?,?,?)',(token,uid,100,expiry))
    def read(token,clock):
        return db.execute('SELECT u.id,u.email FROM learner_sessions s JOIN learner_users u ON u.id=s.user_id WHERE s.token_hash=? AND s.expires_at>?',(token,clock)).fetchone()
    assert read('hash-a',200)==('a','synthetic-a@example.invalid')
    assert read('hash-b',200)==('b','synthetic-b@example.invalid')
    assert read('hash-old',200) is None
    db.execute('DELETE FROM learner_users WHERE id=?',('a',))
    assert not db.execute('SELECT 1 FROM learner_sessions WHERE user_id=?',('a',)).fetchone()
    assert read('hash-b',200)==('b','synthetic-b@example.invalid')
    for invalid in [('hash-c','nonexistent',900),('hash-new','b',100)]:
        try:
            db.execute('INSERT INTO learner_sessions VALUES (?,?,?,?)',(invalid[0],invalid[1],100,invalid[2]))
        except sqlite3.IntegrityError:
            pass
        else:
            raise AssertionError('Invalid session accepted')
    print('SQLite schema: two synthetic identities, expiry, deletion cascade, isolation and invalid keys passed.')
if __name__=='__main__':
    main()
