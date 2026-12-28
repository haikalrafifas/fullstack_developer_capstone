# fullstack_developer_capstone — Cars Dealership

**Project name:** fullstack_developer_capstone
**Repository name:** fullstack_developer_capstone
**Application:** Cars Dealership (IBM Full-Stack Developer Capstone)

A responsive full-stack web application for a national U.S. car retailer. Visitors can browse 50 dealership
branches, filter them by state, view dealer details and sentiment-scored customer reviews, register, log in,
and submit new reviews.

## Architecture

| Component | Technology | Default port | Purpose |
| --- | --- | --- | --- |
| Web app & API gateway | Django 4.2 + Django REST Framework | 8000 | Serves static pages, React SPA, auth sessions, and aggregates backend APIs |
| Dealership database API | Node.js + Express + MongoDB/Mongoose | 3030 | Dealership, review, and inventory CRUD |
| Sentiment microservice | Python + Flask + NLTK VADER | 5050 | Classifies review text as `positive`, `negative`, or `neutral` |
| Frontend | React 18 + React Router + Bootstrap/CSS | — | Login, registration, dealers list, dealer details, post review |

The VADER lexicon is bundled in `server/djangoapp/microservices/sentiment/vader_lexicon.zip`, so sentiment
analysis works offline.

## Key API endpoints

| Endpoint | Description |
| --- | --- |
| `POST /djangoapp/login` | Authenticate a user (`{"userName": "...", "password": "..."}`) |
| `GET /djangoapp/logout` | End the current session |
| `POST /djangoapp/registration` | Create a new user account |
| `GET /djangoapp/get_dealers` | Return all dealerships |
| `GET /djangoapp/get_dealers/<state>` | Return dealerships in a state (`All` returns every branch) |
| `GET /djangoapp/dealer/<id>` | Return details of one dealership |
| `GET /djangoapp/reviews/dealer/<id>` | Return reviews with VADER sentiment labels |
| `POST /djangoapp/add_review` | Submit a review (requires login) |
| `GET /djangoapp/get_cars` | Return all car make/model pairs from Django models |
| `GET /djangoapp/get_carmakes` | Return distinct makes/models from the inventory |
| `GET /djangoapp/analyze_review_sentiments?text=...` | Sentiment via Django |
| `GET http://localhost:5050/analyze/<text>` | Sentiment microservice |

Pages: `/` (Home), `/about`, `/contact`, `/dealers`, `/dealers/<state>`, `/dealer/<id>`,
`/postreview/<id>`, `/login`, `/register`, `/admin`.

## Run locally

```bash
# 1. Sentiment microservice
python -m pip install -r server/requirements.txt
python server/djangoapp/microservices/app.py

# 2. Dealership API (MONGODB_URI unset -> seeded JSON store; set it to use MongoDB)
cd server/database && npm install && node app.js

# 3. React build
cd server/frontend && npm install && npm run build

# 4. Django
cd server
python manage.py migrate
python manage.py createsuperuser   # e.g. username "root"
python manage.py runserver 0.0.0.0:8000
```

Alternatively, run the containerized stack with MongoDB:

```bash
cd server/database
docker compose up --build
```

## Deployment (IBM Cloud Code Engine)

`deploy/code-engine.sh` builds and deploys the MongoDB API, sentiment service and Django web app to
IBM Cloud Code Engine using the Dockerfiles in `deploy/` and `server/database/Dockerfile`.
Set `IBMCLOUD_API_KEY`, `SN_ICR_NAMESPACE`, and `CE_PROJECT` as environment variables or GitHub Actions
secrets; the CI/CD workflow in `.github/workflows/cicd.yml` runs build and validation checks on every push
and can deploy when those secrets are present.

## License

MIT — see `LICENSE`.
