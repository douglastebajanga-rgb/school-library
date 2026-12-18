ALTER TABLE books ADD COLUMN IF NOT EXISTS search_vector tsvector
  GENERATED ALWAYS AS (
    to_tsvector('english', coalesce(title, '') || ' ' || coalesce(author, ''))
  ) STORED;
CREATE INDEX IF NOT EXISTS idx_books_search ON books USING GIN (search_vector);
