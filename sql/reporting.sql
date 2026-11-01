-- Replace the saved query if we run this again.
DROP VIEW IF EXISTS OrderReporting;

CREATE VIEW OrderReporting AS
SELECT
    -- Bring in the order details and the zone name.
    o.OrderID,
    o.ZoneID,
    z.ZoneName,
    o.ItemCount,
    o.ReceivedTime,
    o.PromisedTime,
    o.CompletedTime,
    o.Status,

    -- Calculate hours only for completed orders.
    CASE
        WHEN o.Status = 'Completed'
        THEN (
            CAST(strftime('%s', o.CompletedTime) AS INTEGER)
            - CAST(strftime('%s', o.ReceivedTime) AS INTEGER)
        ) / 3600.0
        ELSE NULL
    END AS FulfillmentHours,

    -- Completed orders get 1 if on time and 0 if late.
    -- Other statuses stay blank so they don't affect the average.
    CASE
        WHEN o.Status = 'Completed'
             AND o.CompletedTime <= o.PromisedTime
        THEN 1
        WHEN o.Status = 'Completed'
        THEN 0
        ELSE NULL
    END AS OnTimeFlag,

    -- Count errors and late completed orders as exceptions.
    CASE
        WHEN o.Status = 'Error'
             OR (
                 o.Status = 'Completed'
                 AND o.CompletedTime > o.PromisedTime
             )
        THEN 1
        ELSE 0
    END AS DelayedOrErrorFlag

-- Match each order with its warehouse zone.
FROM Orders AS o
INNER JOIN Zones AS z
    ON o.ZoneID = z.ZoneID;