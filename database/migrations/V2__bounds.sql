SET NAMES utf8mb4;
USE cinema_schedule;
-- Apply once after inspecting existing rows; CHECK validation never rewrites data.
ALTER TABLE movie ADD CONSTRAINT ck_movie_bounds CHECK (duration BETWEEN 1 AND 600 AND CHAR_LENGTH(title) BETWEEN 1 AND 200 AND CHAR_LENGTH(genre) BETWEEN 1 AND 100 AND (description IS NULL OR CHAR_LENGTH(description)<=10000) AND status IN ('ACTIVE','INACTIVE'));
ALTER TABLE hall ADD CONSTRAINT ck_hall_bounds CHECK (rows_count BETWEEN 1 AND 100 AND seats_per_row BETWEEN 1 AND 100 AND CHAR_LENGTH(name) BETWEEN 1 AND 100);
ALTER TABLE showtime ADD CONSTRAINT ck_showtime_bounds CHECK (price>=0 AND end_time>start_time AND status IN ('SCHEDULED','CANCELLED'));
