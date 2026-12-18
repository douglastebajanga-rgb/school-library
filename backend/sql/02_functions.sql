CREATE OR REPLACE FUNCTION fn_calculate_fine(p_loan_id INT, p_daily_rate NUMERIC DEFAULT 10)
RETURNS NUMERIC AS $$
DECLARE
  v_due DATE;
  v_returned DATE;
  v_days_overdue INT;
BEGIN
  SELECT due_at::date, COALESCE(returned_at::date, CURRENT_DATE)
  INTO v_due, v_returned
  FROM loans WHERE loan_id = p_loan_id;
  IF NOT FOUND THEN RETURN 0; END IF;
  v_days_overdue := GREATEST(0, v_returned - v_due);
  RETURN v_days_overdue * p_daily_rate;
END;
$$ LANGUAGE plpgsql STABLE;
