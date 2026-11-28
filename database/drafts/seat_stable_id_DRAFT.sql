-- DRAFT ONLY: pending group confirmation. Do not execute in the existing database.
-- Proposed physical seats owned by schedule service; no showtime_seat mutations here.
CREATE TABLE seat (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  hall_id BIGINT NOT NULL,
  row_no INT NOT NULL,
  seat_number INT NOT NULL,
  seat_no VARCHAR(32) NOT NULL,
  enabled BOOLEAN NOT NULL DEFAULT TRUE,
  CONSTRAINT fk_seat_hall FOREIGN KEY (hall_id) REFERENCES hall(id),
  CONSTRAINT uq_seat_position UNIQUE (hall_id,row_no,seat_number),
  CONSTRAINT ck_seat_position CHECK (row_no BETWEEN 1 AND 100 AND seat_number BETWEEN 1 AND 100)
);
-- Illustrative bounded backfill, only after approval and backup:
INSERT INTO seat(hall_id,row_no,seat_number,seat_no)
WITH RECURSIVE numbers(n) AS (
  SELECT 1 UNION ALL SELECT n+1 FROM numbers WHERE n<100
)
SELECT h.id,r.n,c.n,CONCAT(r.n,'-',c.n)
FROM hall h JOIN numbers r ON r.n<=h.rows_count JOIN numbers c ON c.n<=h.seats_per_row
WHERE NOT EXISTS (SELECT 1 FROM seat s WHERE s.hall_id=h.id AND s.row_no=r.n AND s.seat_number=c.n);
-- Validate counts per hall and preserve the generated IDs permanently.
-- showtime_seat is a separate order-service migration, intentionally not included.
