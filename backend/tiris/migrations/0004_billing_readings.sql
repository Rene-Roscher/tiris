-- A reading from the supplier's yearly bill starts a billing year; an own reading (a photo of the meter) only
-- refines the forecast. Until now every real (not estimated) reading started a billing year, so existing real
-- readings are taken as bill readings, which keeps every forecast as it was.
ALTER TABLE meter_readings ADD COLUMN billing BOOLEAN NOT NULL DEFAULT FALSE;
UPDATE meter_readings SET billing = NOT estimated;
