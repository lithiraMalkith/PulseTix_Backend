# 🎵 PulseTix — Musical Events Admin Backend

<p align="center">
  <a href="https://fastapi.tiangolo.com" target="_blank" rel="noreferrer">
    <img src="https://raw.githubusercontent.com/devicons/devicon/master/icons/fastapi/fastapi-original.svg" alt="FastAPI" width="50" height="50" style="margin: 0 10px;"/>
  </a>
  <a href="https://supabase.com" target="_blank" rel="noreferrer">
    <img src="https://cdn.simpleicons.org/supabase/3ECF8E" alt="Supabase" width="50" height="50" style="margin: 0 10px;"/>
  </a>
  <a href="https://www.python.org" target="_blank" rel="noreferrer">
    <img src="https://raw.githubusercontent.com/devicons/devicon/master/icons/python/python-original.svg" alt="Python" width="50" height="50" style="margin: 0 10px;"/>
  </a>
  <a href="https://google.com" target="_blank" rel="noreferrer">
    <img src="https://raw.githubusercontent.com/devicons/devicon/master/icons/googlecloud/googlecloud-original.svg" alt="Google Cloud" width="50" height="50" style="margin: 0 10px;"/>
  </a>
  <a href="https://jinja.palletsprojects.com" target="_blank" rel="noreferrer">
    <img src="https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/jinja/jinja-original.svg" alt="Jinja2" width="50" height="50" style="margin: 0 10px;"/>
  </a>
  <a href="https://www.chartjs.org" target="_blank" rel="noreferrer">
    <img src="https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/chartjs/chartjs-original.svg" alt="Chart.js" width="50" height="50" style="margin: 0 10px;"/>
  </a>
</p>

<p align="center">
  <b>FastAPI</b> &nbsp;•&nbsp;
  <b>Supabase (PostgreSQL)</b> &nbsp;•&nbsp;
  <b>Python</b> &nbsp;•&nbsp;
  <b>Google OAuth</b> &nbsp;•&nbsp;
  <b>Jinja2 Templates</b> &nbsp;•&nbsp;
  <b>Chart.js</b>
</p>

---

**PulseTix** is a feature-rich, high-performance FastAPI administration backend designed for managing musical events, supervising ticket sales, and analyzing revenues. It features a responsive Jinja2 admin panel powered by Chart.js, robust Google OAuth login access control, and integrates seamlessly with Supabase for real-time Postgres storage.

---

## ✨ Features

- 🔐 **Google OAuth Admin Portal** — Secure login restricted to whitelisted administrator emails.
- 📅 **Event Operations** — Create, modify, and terminate live music events with direct Supabase syncing.
- 🎫 **Ticket Purchase Engine** — Public REST API to handle bookings with database transaction safety and availability limits.
- 📊 **Interactive Analytics** — Gorgeous dashboard using Chart.js showcasing revenue streams, ticket occupancy, and timeline trackers.
- 📋 **Detailed Event Auditing** — Real-time performance indicators per-event, transaction histories, and ticket-holder lists.
- ☁️ **Colab-Ready Deployment** — Out-of-the-box support for hosting on Google Colab tunnels (via ngrok).

---

## 🛠️ Tech Stack & Architecture

### Database Schema (ERD)

The database layers are configured with strict constraints and Row-Level Security (RLS) policies. Here is the relational layout:

```mermaid
erDiagram
    events {
        uuid id PK "gen_random_uuid()"
        text title "Not Null"
        text date "Not Null"
        text time "Not Null"
        text venue "Not Null"
        text city "Not Null"
        text category "Default 'Other'"
        numeric price "Check > 0"
        text image
        text description
        text_array lineup
        integer total_tickets "Default 100"
        timestamptz created_at "Default NOW()"
    }
    tickets {
        uuid id PK "gen_random_uuid()"
        uuid event_id FK "References events(id) ON DELETE CASCADE"
        text buyer_name "Not Null"
        text buyer_email "Not Null"
        integer quantity "Check > 0"
        text tier "ga, vip, backstage"
        numeric total_price "Not Null"
        timestamptz purchased_at "Default NOW()"
    }
    events ||--o{ tickets : "has"
```

---

## 📁 Project Structure

```
musical-events-backend/
├── app/
│   ├── main.py                  # FastAPI server bootstrapper
│   ├── core/
│   │   ├── config.py            # Global Settings (pydantic-settings)
│   │   ├── database.py          # Supabase client instantiation
│   │   └── auth.py              # OAuth flow & secure session utilities
│   ├── routers/
│   │   ├── auth.py              # Authentication endpoints (/admin/login, callback, logout)
│   │   ├── admin_ui.py          # Server-rendered pages (Jinja2 templates)
│   │   ├── events.py            # API routing for Event models
│   │   └── tickets.py           # API routing for Ticket bookings & Analytics
│   ├── schemas/
│   │   └── schemas.py           # Pydantic schemas for data serialization
│   └── templates/
│       ├── base.html            # Core layout & shared sidebar menu
│       ├── login.html           # Modern Google Auth landing portal
│       ├── dashboard.html       # Analytics dashboard & Chart.js instances
│       └── event_detail.html    # Event inspect tool & guest list
├── supabase_schema.sql          # Primary SQL Schema & seed data
├── colab_runner.ipynb           # Automated playground notebook for Colab
├── requirements.txt             # Project requirements
└── .env.example                 # Configuration boilerplate
```

---

## 🚀 Getting Started

Follow these steps to run StageCraft locally on your machine.

### 1. Database Provisioning (Supabase)
1. Head over to [Supabase](https://supabase.com) and spin up a new PostgreSQL project.
2. In the **SQL Editor** tab, paste the queries in [supabase_schema.sql](file:///c:/Users/lithi/OneDrive/Intersteller/Documents/CodeZela%20Demo/musical-events-backend/supabase_schema.sql) and run them.
3. Obtain your project's **API URL**, **anon public key**, and **service role key** under *Project Settings* -> *API*.

### 2. Google OAuth Credentials
1. Navigate to the [Google Cloud Console](https://console.cloud.google.com).
2. Create/select a project, and go to **APIs & Services** -> **Credentials**.
3. Create an **OAuth 2.0 Client ID** as a *Web Application*.
4. Enter the Authorized Redirect URI:
   `http://localhost:8000/admin/auth/callback`
5. Keep your **Client ID** and **Client Secret** handy.

### 3. Environment Parameters Setup
Create a `.env` configuration file inside the root directory:

```bash
cp .env.example .env
```

Open `.env` and fill in the details:

```env
SUPABASE_URL=https://your-project-id.supabase.co
SUPABASE_KEY=your-anon-key
SUPABASE_SERVICE_KEY=your-service-role-key
GOOGLE_CLIENT_ID=your-google-oauth-client-id
GOOGLE_CLIENT_SECRET=your-google-oauth-client-secret
SECRET_KEY=generate-a-strong-random-session-secret-key
BASE_URL=http://localhost:8000
ADMIN_EMAILS=admin1@gmail.com,admin2@gmail.com
```

### 4. Running the Server

Install all dependencies inside your virtual environment and launch Uvicorn:

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Your server will boot at `http://localhost:8000`. You can visit:
* **Admin Dashboard:** `http://localhost:8000/admin/login`
* **Swagger Interactive Docs:** `http://localhost:8000/docs`

---

## 🛜 Cloud Deployment via Google Colab

If you want to host PulseTix quickly online for demo purposes:
1. Open the [colab_runner.ipynb](file:///c:/Users/lithi/OneDrive/Intersteller/Documents/CodeZela%20Demo/musical-events-backend/colab_runner.ipynb) file inside Google Colab.
2. Fill your environment variables directly into **Cell 3**.
3. Execute the playbook.
4. Copy the generated `ngrok` domain and add it as an Authorized Redirect URI to your Google OAuth client: `https://<your-ngrok-subdomain>.ngrok-free.app/admin/auth/callback`.

> [!WARNING]  
> Free `ngrok` URLs change on each execution. For stable deployments, use custom domains or static web services (e.g. Render, Railway).

---

## 🔌 API Documentation Reference

### 🌐 Public Endpoints (Accessible by Frontend)

| Method | Endpoint | Description | Payload |
|:---|:---|:---|:---|
| <kbd>GET</kbd> | `/api/events/` | Retrieve all active events | None |
| <kbd>GET</kbd> | `/api/events/{id}` | Inspect a single event's parameters | None |
| <kbd>POST</kbd> | `/api/tickets/` | Create a ticket booking reservation | `TicketCreate` JSON |

### 🛠️ Admin Endpoints (Session Token Required)

| Method | Endpoint | Description |
|:---|:---|:---|
| <kbd>POST</kbd> | `/api/events/` | Provision a new event item |
| <kbd>PATCH</kbd> | `/api/events/{id}` | Modify attributes of a targeted event |
| <kbd>DELETE</kbd> | `/api/events/{id}` | Permanently remove an event from directory |
| <kbd>GET</kbd> | `/api/tickets/event/{id}` | Pull buyer registrations list for an event |
| <kbd>GET</kbd> | `/api/tickets/admin/dashboard` | Generate aggregated statistics for Chart.js |

---

## 💻 Schema Integration (TypeScript)

The objects sent by `/api/events/` are structure-aligned with the frontend Model:

```typescript
export type EventItem = {
  id: string;
  title: string;
  date: string;
  time: string;
  venue: string;
  city: string;
  category: string;
  price: number;
  image: string;
  description: string;
  lineup: string[];
  // Backend audit attributes (safe to omit on client layouts):
  tickets_sold?: number;
  revenue?: number;
  total_tickets?: number;
  created_at?: string;
};
```
