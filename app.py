import os
from flask import Flask,render_template,request,redirect,url_for,session,abort,flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash,check_password_hash
from flask_wtf.csrf import CSRFProtect
from urllib.parse import urlparse
app=Flask(__name__)
app.config.update(SECRET_KEY=os.getenv('SECRET_KEY') or os.urandom(32),SQLALCHEMY_DATABASE_URI=os.getenv('DATABASE_URL','sqlite:///anime.db').replace('postgres://','postgresql://',1),SESSION_COOKIE_HTTPONLY=True,SESSION_COOKIE_SAMESITE='Lax',SESSION_COOKIE_SECURE=bool(os.getenv('RENDER')))
db=SQLAlchemy(app); CSRFProtect(app)
class User(db.Model):
 id=db.Column(db.Integer,primary_key=True); email=db.Column(db.String(200),unique=True); password=db.Column(db.String(300)); name=db.Column(db.String(120)); role=db.Column(db.String(20),default='customer'); phone=db.Column(db.String(40)); gender=db.Column(db.String(40)); dob=db.Column(db.String(20)); avatar=db.Column(db.String(1000)); cover=db.Column(db.String(1000))
class Anime(db.Model):
 id=db.Column(db.Integer,primary_key=True); title=db.Column(db.String(200)); kind=db.Column(db.String(20)); episode=db.Column(db.String(100)); language=db.Column(db.String(80)); description=db.Column(db.Text); poster=db.Column(db.String(1000)); video=db.Column(db.String(1000)); downloadable=db.Column(db.Boolean,default=False)
class Activity(db.Model):
 id=db.Column(db.Integer,primary_key=True); user_id=db.Column(db.Integer,db.ForeignKey('user.id')); anime_id=db.Column(db.Integer,db.ForeignKey('anime.id')); kind=db.Column(db.String(20)); anime=db.relationship(Anime)
def user(): return db.session.get(User,session.get('uid')) if session.get('uid') else None
def require(admin=False):
 u=user()
 if not u or (admin and u.role!='admin'): abort(403)
 return u
def safeurl(s):
 s=s.strip(); p=urlparse(s)
 if s and (p.scheme!='https' or not p.netloc): abort(400)
 return s
@app.context_processor
def ctx(): return dict(me=user())
@app.route('/')
def home():
 q=request.args.get('q',''); return render_template('index.html',items=Anime.query.filter(Anime.title.ilike('%'+q+'%')).all(),heading='Discover anime')
@app.route('/login/<role>',methods=['GET','POST'])
def login(role):
 if role not in ('admin','customer'): abort(404)
 if request.method=='POST':
  u=User.query.filter_by(email=request.form['email'].lower().strip(),role=role).first()
  if u and check_password_hash(u.password,request.form['password']): session.clear(); session['uid']=u.id; return redirect(url_for('manage' if role=='admin' else 'home'))
  flash('Invalid credentials')
 return render_template('auth.html',role=role,register=False)
@app.route('/register',methods=['GET','POST'])
def register():
 if request.method=='POST':
  e=request.form['email'].lower().strip(); p=request.form['password']
  if len(p)<8 or User.query.filter_by(email=e).first(): flash('Use a unique email and at least 8 password characters')
  else:
   db.session.add(User(email=e,password=generate_password_hash(p),name=request.form['name'],role='customer')); db.session.commit(); return redirect(url_for('login',role='customer'))
 return render_template('auth.html',role='customer',register=True)
@app.post('/logout')
def logout(): session.clear(); return redirect('/')
@app.route('/admin')
def manage(): require(True); return render_template('admin.html',items=Anime.query.all(),count=User.query.filter_by(role='customer').count())
@app.route('/admin/edit',defaults={'id':None},methods=['GET','POST'])
@app.route('/admin/edit/<int:id>',methods=['GET','POST'])
def edit(id):
 require(True); a=db.get_or_404(Anime,id) if id else Anime()
 if request.method=='POST':
  for k in ('title','kind','episode','language','description'): setattr(a,k,request.form.get(k,''))
  for k in ('poster','video'): setattr(a,k,safeurl(request.form.get(k,'')))
  a.downloadable='downloadable' in request.form; db.session.add(a); db.session.commit(); return redirect('/admin')
 return render_template('edit.html',a=a)
@app.post('/admin/delete/<int:id>')
def delete(id):
 require(True); a=db.get_or_404(Anime,id); Activity.query.filter_by(anime_id=id).delete(); db.session.delete(a); db.session.commit(); return redirect('/admin')
@app.route('/watch/<int:id>')
def watch(id):
 u=require(); a=db.get_or_404(Anime,id); db.session.add(Activity(user_id=u.id,anime_id=id,kind='history')); db.session.commit(); return render_template('watch.html',a=a)
@app.post('/save/<int:id>')
def save(id):
 u=require(); db.get_or_404(Anime,id); old=Activity.query.filter_by(user_id=u.id,anime_id=id,kind='saved').first()
 if old: db.session.delete(old)
 else: db.session.add(Activity(user_id=u.id,anime_id=id,kind='saved'))
 db.session.commit(); return redirect('/library')
@app.route('/<section>')
def collection(section):
 if section not in ('library','history'): abort(404)
 u=require(); rows=Activity.query.filter_by(user_id=u.id,kind='saved' if section=='library' else 'history').order_by(Activity.id.desc()).all(); return render_template('index.html',items=list(dict.fromkeys(r.anime for r in rows)),heading=section.title())
@app.route('/profile',methods=['GET','POST'])
def profile():
 u=require()
 if request.method=='POST':
  for k in ('name','phone','gender','dob'): setattr(u,k,request.form.get(k,''))
  for k in ('avatar','cover'): setattr(u,k,safeurl(request.form.get(k,'')))
  db.session.commit(); flash('Profile saved')
 return render_template('profile.html',u=u)
with app.app_context():
 db.create_all(); e=os.getenv('ADMIN_EMAIL'); p=os.getenv('ADMIN_PASSWORD')
 if e and p and len(p)>=12 and not User.query.filter_by(email=e.lower()).first():
  db.session.add(User(email=e.lower(),password=generate_password_hash(p),name='Administrator',role='admin')); db.session.commit()
if __name__=='__main__': app.run()
