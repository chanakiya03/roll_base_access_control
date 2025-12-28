Campus Portal - Full Django project (Signup, Login, RBAC dashboards)

Setup:
1. python -m venv venv
2. venv\Scripts\activate   (Windows) OR source venv/bin/activate (mac/linux)
3. pip install -r requirements.txt
4. python manage.py makemigrations
5. python manage.py migrate
6. python manage.py seed_rbac
7. python manage.py runserver

Default admin from seed_rbac: admin / adminpass123
