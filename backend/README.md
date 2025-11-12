# backend
meduzzen internship backend part

====================================================================================
            Welcome to the Quiz App!
It is an app developed for the Meduzzen internship.
====================================================================================

                In order to launch the app, you have to:
1. Install python 3.x+
2. Install poetry (curl -sSL https://install.python-poetry.org | python3 -)
4. Activate virtualenv (windows: `.venv\Scripts\activate`, linux: `source .venv/bin/activate`)
5. Navigate to the root project folder `backend`
6. Run `poetry install --no-root`, 
7. Run in terminal `cp .env.example .env`, fill the data
8. Run `poetry run uvicorn app.main:app --reload` or `poetry run python -m app.main`
9. Congrats!
10. To run tests, run `poetry run pytest`


====================================================================================


                To run app in docker container:
1. Install docker
2. Build image `docker build -t myapp .`
3. Run docker in container: `docker run -p 8000:8000 myapp`backend
   (`docker run -d -p 8000:8000 myapp`) - detached mode


====================================================================================


                Docker containers/docker compose:
1. Install docker compose v2+
2. Make sure you have ports 5432, 6379, 8000 free.
3. navigate to backend folder
4. run `docker compose up -d --build`


====================================================================================


                ALEMBIC MIGRATION:
1. run `poetry add alembic`
2. run `alembic init -t async migration`
3. in `alembic.ini` change `sqlalchemy.url` to your database url
4. in `alembic/env.py` import your `Base` class, models, url
5. after `config = context.config` paste the following: `config.set_main_option("sqlalchemy.url", app_settings.db.db_url)`
6. set `target.metadata` to `Base.metadata`
7. run `alembic revision --autogenerate -m "initial revision"`
8. run `alembic upgrade head`


====================================================================================

AWS DEPLOY
1.Create account on aws
2.Create ec2 instance
3.download key pair, run `chmod 400 <key_file.pem>`
4.using ssh client and key, connect to your machine using ssh -i <key_file.pem> <OS>@<address>
4.run `sudo apt update && sudo apt upgrade -y`, `sudo apt install python3-pip python3.12-venv git nginx -y
5. install poetry  `curl -sSL https://install.python-poetry.org | python3 -`
6.Install docker
7.Install docker compose
8.clone your repo
9.fill your env
10.create RDS instance for POSTGRE
11.connect him with ec2 instance in aws console
12.retrieve connection infos and copy it to .env
13.edit alembic.ini
14.run migration
15.Navigate to aws console, type ElasticSearch, choose redis oss
16.make a connection between ec2 and elacticsearch instances
17.fill your vars in .env
18.Run docker compose
19.Run docker compose up -d --build
20.Run docker compose down