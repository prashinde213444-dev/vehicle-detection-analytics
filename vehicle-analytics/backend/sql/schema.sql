CREATE TABLE IF NOT EXISTS vehicle_events (
    id BIGSERIAL PRIMARY KEY,
    source_id VARCHAR(100) NOT NULL,
    pipeline_session_id VARCHAR(100) NOT NULL,
    track_id BIGINT NOT NULL,
    line_id VARCHAR(100) NOT NULL,
    vehicle_type VARCHAR(50) NOT NULL,
    vehicle_color VARCHAR(50) NOT NULL DEFAULT 'unknown',
    direction VARCHAR(10) NOT NULL CHECK (direction IN ('in', 'out')),
    confidence REAL NOT NULL CHECK (confidence >= 0 AND confidence <= 1),
    color_confidence REAL CHECK (color_confidence IS NULL OR (color_confidence >= 0 AND color_confidence <= 1)),
    crossed_at TIMESTAMPTZ NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_vehicle_event_track_line UNIQUE (source_id, pipeline_session_id, track_id, line_id)
);

CREATE INDEX IF NOT EXISTS idx_vehicle_events_crossed_at
    ON vehicle_events (crossed_at DESC);
CREATE INDEX IF NOT EXISTS idx_vehicle_events_type
    ON vehicle_events (vehicle_type);
CREATE INDEX IF NOT EXISTS idx_vehicle_events_color
    ON vehicle_events (vehicle_color);
CREATE INDEX IF NOT EXISTS idx_vehicle_events_direction
    ON vehicle_events (direction);
