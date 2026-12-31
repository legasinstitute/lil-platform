import os,sys,datetime
os.environ.update(PORTAL_TESTING="1",DJANGO_SETTINGS_MODULE="lilportal.settings"); HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,"..","..","portal"))
import django; django.setup()
from django.utils import timezone as T
from django.contrib.auth import get_user_model, SESSION_KEY, BACKEND_SESSION_KEY, HASH_SESSION_KEY
from django.contrib.sessions.backends.db import SessionStore
from students.models import *
U=get_user_model(); out={}
def mk(email,first,onb=True):
    u=U.objects.create_user(username="sub-"+email,email=email); s=Student.objects.create(user=u,sub="sub-"+email,first_name=first,last_name="Kamara")
    if onb:
        s.onboarded_at=T.now(); s.date_of_birth=datetime.date(2000,1,1); s.education_level="sss"; s.goal="first_job"; s.country="Sierra Leone"; s.city="Freetown"; s.save()
    x=SessionStore(); x[SESSION_KEY]=str(u.pk); x[BACKEND_SESSION_KEY]="students.auth.LilOIDCBackend"; x[HASH_SESSION_KEY]=u.get_session_auth_hash(); x["oidc_id_token_expiration"]=9999999999; x.save(); out[email.split("@")[0]]=x.session_key
    return u,s
mk("new@x.test","Nia",False); mk("empty@x.test","Eli")
u,s=mk("full@x.test","Ama")
for p in ("foundations","it-support"): PathEnrolment.objects.create(student=s,path_id=p)
for c,pc in (("digital-essentials",100),("online-safety",100),("ai-for-everyone",40),("productivity-office",0)):
    Enrolment.objects.create(student=s,course_id=c,percent=pc,setup_confirmed_at=T.now(),completed_at=T.now() if pc==100 else None)
s.foundations_exempt=True; s.save()
Certificate.objects.create(student=s,kind=Certificate._meta.get_field("kind").choices[0][0],subject_type="course",subject_id="digital-essentials",subject_title="Digital Essentials",recipient_name="Ama Kamara")
tu,_=mk("tutor@x.test","Tom"); t=Tutor.objects.create(user=tu,name="Tom Bangura",headline="Network engineer",bio="Ten years in networks.",contact="tom@x.test")
TutorAssignment.objects.create(tutor=t,scope="course",scope_id="online-safety")
c=Cohort.objects.create(name="Freetown, January 2027",path_id="foundations",summary="Tuesday evenings",starts_on=datetime.date(2027,1,5)); CohortMembership.objects.create(student=s,cohort=c)
Event.objects.create(title="Welcome session",summary="Meet your tutor and the class",starts_at=T.now()+datetime.timedelta(days=2),host_name="Tom Bangura",join_url="https://meet.example.test/lil")
Event.objects.create(title="Past class with recording",starts_at=T.now()-datetime.timedelta(days=9),recording_url="https://video.example.test/1")
h=HelpThread.objects.create(student=s,course_id="online-safety",subject="lil-check does not start"); HelpReply.objects.create(thread=h,author_email="full@x.test",author_name="Ama",body="It says command not found."); HelpReply.objects.create(thread=h,author_email="tom@x.test",author_name="Tom",from_staff=True,body="Open a new terminal and try again.")
Announcement.objects.create(title="New lessons",body="Interactive lessons are here.",status="sent",sent_at=T.now())
import json; json.dump(out,open(os.path.join(HERE,"portal.json"),"w")); print(out)
from students.models import TaskSubmission, Student as _S
from students import catalogue as _c
_s=_S.objects.get(user__email__startswith="full"); _t=next(k for k in _c._data()["work"] if k.startswith("web-development"))
for i,(n,a) in enumerate([("<script>alert(1)</script> My write-up. Repo: https://github.com/me/site\n\nI tested it on my phone.",1),("Second piece",1),("Third",2)]):
    TaskSubmission.objects.create(student=_s,course_id="web-development",module_id=_t if i!=1 else _t+"x",title="Task: "+(_c.work(_t)["title"] if i!=1 else "Unknown brief"),moodle_id=901+i,attempt=a,notes=n,files=[{"id":7,"name":"notes & plan.pdf","size":123456}] if i!=2 else [])
