-- ============================================================
-- StageCraft — Supabase Schema
-- Run this in your Supabase project SQL editor
-- ============================================================

-- ── Events table ──────────────────────────────────────────
CREATE TABLE IF NOT EXISTS events (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  title           TEXT NOT NULL,
  date            TEXT NOT NULL,
  time            TEXT NOT NULL,
  venue           TEXT NOT NULL,
  city            TEXT NOT NULL,
  category        TEXT NOT NULL DEFAULT 'Other',
  price           NUMERIC(10,2) NOT NULL CHECK (price > 0),
  image           TEXT NOT NULL DEFAULT '',
  description     TEXT NOT NULL DEFAULT '',
  lineup          TEXT[] NOT NULL DEFAULT '{}',
  total_tickets   INTEGER NOT NULL DEFAULT 100 CHECK (total_tickets > 0),
  created_at      TIMESTAMPTZ DEFAULT NOW()
);

-- ── Tickets table ─────────────────────────────────────────
CREATE TABLE IF NOT EXISTS tickets (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  event_id        UUID NOT NULL REFERENCES events(id) ON DELETE CASCADE,
  buyer_name      TEXT NOT NULL,
  buyer_email     TEXT NOT NULL,
  quantity        INTEGER NOT NULL CHECK (quantity > 0),
  tier            TEXT NOT NULL DEFAULT 'ga' CHECK (tier IN ('ga', 'vip', 'backstage')),
  total_price     NUMERIC(10,2) NOT NULL,
  purchased_at    TIMESTAMPTZ DEFAULT NOW()
);

-- ── Indexes ───────────────────────────────────────────────
CREATE INDEX IF NOT EXISTS idx_tickets_event_id ON tickets(event_id);
CREATE INDEX IF NOT EXISTS idx_events_date      ON events(date);

-- ── Row-Level Security ────────────────────────────────────
-- Events: public read, service-role write (admin only via backend)
ALTER TABLE events ENABLE ROW LEVEL SECURITY;
CREATE POLICY "Public read events"
  ON events FOR SELECT USING (true);

-- Tickets: service-role only (no direct public access)
ALTER TABLE tickets ENABLE ROW LEVEL SECURITY;
-- No public policies — backend uses service-role key to bypass RLS

-- ── Sample seed data (optional) ───────────────────────────
INSERT INTO events (title, date, time, venue, city, category, price, image, description, lineup, total_tickets)
VALUES
  (
    'Midnight Jazz Festival',
    '2025-09-15', '20:00',
    'Blue Note Lounge', 'New York',
    'Jazz', 65.00,
    'https://images.unsplash.com/photo-1514320291840-2e0a9bf2a9ae?w=800',
    'An intimate evening of world-class jazz featuring legendary musicians from around the globe.',
    ARRAY['Miles Davis Tribute Band', 'Coltrane Collective', 'Sarah Chen Quartet'],
    200
  ),
  (
    'Symphony Under the Stars',
    '2025-10-05', '19:30',
    'Royal Concert Hall', 'London',
    'Classical', 120.00,
    'https://images.unsplash.com/photo-1465847899084-d164df4dedc6?w=800',
    'Experience Beethoven and Brahms performed by the city''s finest orchestra in a stunning outdoor setting.',
    ARRAY['London Symphony Orchestra', 'Elena Vasquez (Soloist)'],
    500
  ),
  (
    'Neon Dreams Electronic Night',
    '2025-11-22', '22:00',
    'Warehouse 23', 'Berlin',
    'Electronic', 45.00,
    'https://images.unsplash.com/photo-1470225620780-dba8ba36b745?w=800',
    'A cutting-edge electronic music experience with immersive visuals and state-of-the-art sound.',
    ARRAY['DJ Axiom', 'Pulse Protocol', 'Nova System'],
    800
  )
ON CONFLICT DO NOTHING;
