-- Find the crime scene report for the theft on Humphrey Street
SELECT *
FROM crime_scene_reports
WHERE year = 2024
  AND month = 7
  AND day = 28
  AND street = 'Humphrey Street';

-- Find interviews from the same day that mention the bakery
SELECT name, transcript
FROM interviews
WHERE year = 2024
  AND month = 7
  AND day = 28
  AND transcript LIKE '%bakery%';

-- Check bakery security logs for cars that exited shortly after the theft
SELECT *
FROM bakery_security_logs
WHERE year = 2024
  AND month = 7
  AND day = 28
  AND hour = 10
  AND minute BETWEEN 15 AND 25
  AND activity = 'exit';

-- Match the license plates from the bakery parking lot to people
SELECT name, license_plate
FROM people
WHERE license_plate IN (
  '5P2BI95',
  '94KL13X',
  '6P58WS2',
  '4328GD8',
  'G412CB7',
  'L93JTIZ',
  '322W7JE',
  '0NTHK55'
);

-- Find which suspects withdrew money from the ATM on Leggett Street
SELECT people.name
FROM atm_transactions
JOIN bank_accounts ON bank_accounts.account_number = atm_transactions.account_number
JOIN people ON people.id = bank_accounts.person_id
WHERE atm_transactions.year = 2024
  AND atm_transactions.month = 7
  AND atm_transactions.day = 28
  AND atm_transactions.atm_location = 'Leggett Street'
  AND atm_transactions.transaction_type = 'withdraw';

-- Find the earliest flight leaving Fiftyville on July 29, 2024
SELECT id, origin_airport_id, destination_airport_id, hour, minute
FROM flights
WHERE year = 2024
  AND month = 7
  AND day = 29
ORDER BY hour, minute
LIMIT 1;

-- Find the city corresponding to the destination airport
SELECT city
FROM airports
WHERE id = 4;

-- Find passengers on the earliest flight
SELECT people.name
FROM passengers
JOIN people ON passengers.passport_number = people.passport_number
WHERE passengers.flight_id = 36;

-- Find phone calls under one minute made by suspects on the day of the theft
SELECT caller.name AS caller, receiver.name AS receiver, phone_calls.duration
FROM phone_calls
JOIN people AS caller ON phone_calls.caller = caller.phone_number
JOIN people AS receiver ON phone_calls.receiver = receiver.phone_number
WHERE phone_calls.year = 2024
  AND phone_calls.month = 7
  AND phone_calls.day = 28
  AND phone_calls.duration < 60;
