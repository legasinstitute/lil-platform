import os,sys,json
os.environ.update(CONSOLE_TESTING="1",DJANGO_SETTINGS_MODULE="lilconsole.settings"); HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,"..","..","console"))
import django; django.setup()
from django.utils import timezone as T
from django.contrib.auth import get_user_model, SESSION_KEY, BACKEND_SESSION_KEY, HASH_SESSION_KEY
from django.contrib.sessions.backends.db import SessionStore
from access.models import *; from access import audit
U=get_user_model(); out={}
def mk(email,name,owner=False):
    u=U.objects.create_user(username=email,email=email); p=Person.objects.create(user=u,email=email,name=name,is_owner=owner)
    x=SessionStore(); x[SESSION_KEY]=str(u.pk); x[BACKEND_SESSION_KEY]="django.contrib.auth.backends.ModelBackend"; x[HASH_SESSION_KEY]=u.get_session_auth_hash(); x["oidc_login_at"]=T.now().timestamp(); x["reauth_at"]=T.now().timestamp(); x.save(); out[email.split("@")[0]]=x.session_key; return p
mk("owner@x.test","Bockarie Alfred Semion",True); a=mk("viewer@x.test","Vera Viewer"); mk("nobody@x.test","No Rights")
Grant.objects.create(person=a,permission="learners.view")
audit.record("owner@x.test","people.view","list")
json.dump(out,open(os.path.join(HERE,"console.json"),"w")); print(out)
