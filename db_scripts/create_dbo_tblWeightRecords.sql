-- Create the weight tracking table
CREATE TABLE dbo.tblWeightRecords (
    -- Primary Key
    IdWeightRecord INT IDENTITY(1,1) PRIMARY KEY,

    -- Vehicle/Bucket Type
    VehicleType VARCHAR(10) NOT NULL CHECK (VehicleType IN ('c', 'v', 'cv', 'vkt')),

    -- Identifiers
    VehicleIdentifier NVARCHAR(100) NULL,      -- Vehicle registration/ID
    BucketIdentifier NVARCHAR(100) NULL,       -- Bucket ID

    -- Timestamps
    StartDateTime DATETIME NOT NULL DEFAULT GETDATE(),
    EndDateTime DATETIME NULL,

    -- Weight Measurements (in kg)
    FirstWeight DECIMAL(10,2) NULL,            -- First weighing (gross weight)
    SecondWeight DECIMAL(10,2) NULL,           -- Second weighing (empty weight)
    NetWeight DECIMAL(10,2) NULL,              -- Net weight (FirstWeight - SecondWeight)

    -- Tare Weights (in kg)
    TareVehicle DECIMAL(10,2) NULL,            -- Known tare weight of vehicle
    TareBucket DECIMAL(10,2) NULL,             -- Known tare weight of bucket

    -- Status tracking
    Status VARCHAR(50) NOT NULL DEFAULT 'Pending',  -- Pending, FirstWeighed, Completed, Cancelled

    -- Audit fields
    CreatedDate DATETIME NOT NULL DEFAULT GETDATE(),
    ModifiedDate DATETIME NULL,

    -- Optional: reference to original event
    FirstIdAutoEvents INT NULL,                       -- Foreign key to tblEvents
    SecondIdAutoEvents INT NULL,                       -- Foreign key to tblEvents
    ThirdIdAutoEvents INT NULL                       -- Foreign key to tblEvents
);