# jobportal

## Run locally

Start the API from the repository root:

```bash
uvicorn app.main:app --reload --port 8000
```

In a second terminal, start the frontend:

```bash
cd frontend
npm install
npm run dev
```

The development frontend uses `http://localhost:8000` automatically.

## Run production and local together

The production build uses `https://jobportal-i2c5.onrender.com` from `frontend/.env.production`:

```bash
cd frontend
npm run build
npm run preview -- --port 4173
```

You can keep the local frontend at `http://localhost:5173` and the production preview at `http://localhost:4173` running at the same time. Backend CORS accepts both local ports and the deployed Netlify frontend.