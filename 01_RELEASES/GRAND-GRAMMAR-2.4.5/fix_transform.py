from pathlib import Path
P=Path(__file__).parent
fix={10:{'Mina did not check the file and printed it.':'Mina did not check the file or print it.','Did they meet at two and discussed the plan?':'Did they meet at two and discuss the plan?','I did not open the email and downloaded the attachment.':'I did not open the email or download the attachment.'},11:{'Will Lina says she call the technician?':'Does Lina say she will call the technician?','Is the guide says it going to rain?':'Does the guide say it is going to rain?','The group will not probably wait inside.':'The group will probably not wait inside.','The do not review starts at nine on Monday.':'The review does not start at nine on Monday.'},12:{'Do we resumed the work after lunch?':'Did we resume the work after lunch?','We have not already printed the agenda.':'We have not printed the agenda yet.','I have not just sent the file.':'I have not sent the file yet.'},13:{'Did Requests rise in March?':'Did requests rise in March?','Are we preparing a reply and will send it tomorrow?':'Are we preparing a reply, and will we send it tomorrow?'}}
for n,replacements in fix.items():
 p=P/f'part{n:02}'/'units.txt';s=p.read_text()
 for a,b in replacements.items():
  assert '|'+a+'|' in s,a;s=s.replace('|'+a+'|','|'+b+'|')
 p.write_text(s)
# explicit targeted short answers are accepted as models, alternative answers compared by learner.
