CREATE TABLE trips(
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    owner_id BIGINT NOT NULL REFERENCES users (id) ON DELETE CASCADE,
    title TEXT NOT NULL,
    destination TEXT NOT NULL,
    description TEXT,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT trips_dates_check CHECK (end_date>=start_date)
);

CREATE INDEX trips_owner_id_idx ON trips (owner_id);

CREATE TABLE places(
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    trip_id BIGINT NOT NULL REFERENCES trips (id) ON DELETE CASCADE,
    name TEXT NOT NULL,
    address TEXT,
    notes TEXT,
    visit_date DATE,
    visit_time TIME,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT places_time_requires_date CHECK (visit_time IS NULL OR visit_date IS NOT NULL)
);

CREATE INDEX places_trip_id_visit_date_idx ON places (trip_id, visit_date);