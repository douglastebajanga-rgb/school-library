CREATE OR REPLACE FUNCTION fn_update_copy_status()
RETURNS TRIGGER AS $$
BEGIN
  IF TG_OP = 'INSERT' THEN
    UPDATE book_copies SET status='LOANED' WHERE copy_id=NEW.copy_id;
  ELSIF TG_OP = 'UPDATE' AND NEW.returned_at IS NOT NULL AND OLD.returned_at IS NULL THEN
    UPDATE book_copies SET status='AVAILABLE' WHERE copy_id=NEW.copy_id;
  END IF;
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_loan_status ON loans;
CREATE TRIGGER trg_loan_status
AFTER INSERT OR UPDATE ON loans
FOR EACH ROW EXECUTE FUNCTION fn_update_copy_status();
