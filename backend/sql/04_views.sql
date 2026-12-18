CREATE OR REPLACE VIEW v_overdue_loans AS
SELECT
  l.loan_id,
  m.full_name,
  m.class_name,
  b.title,
  l.due_at,
  CURRENT_DATE - l.due_at::date AS days_overdue,
  fn_calculate_fine(l.loan_id) AS estimated_fine
FROM loans l
JOIN members m ON m.member_id = l.member_id
JOIN book_copies bc ON bc.copy_id = l.copy_id
JOIN books b ON b.book_id = bc.book_id
WHERE l.returned_at IS NULL AND l.due_at < CURRENT_DATE;
