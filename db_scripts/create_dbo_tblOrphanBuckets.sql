USE [AxTrax1]
GO

/****** Object:  Table [dbo].[tblOrphanBuckets]    Script Date: 2/2/2026 3:26:20 PM ******/
SET ANSI_NULLS ON
GO

SET QUOTED_IDENTIFIER ON
GO

CREATE TABLE [dbo].[tblOrphanBuckets](
	[IdOrphanBucket] [int] IDENTITY(1,1) NOT NULL,
	[BucketIdentifier] [nvarchar](100) NOT NULL,
	[TareBucket] [decimal](10, 2) NULL,
	[IdAutoEvents] [int] NOT NULL,
	[CreatedDate] [datetime] NOT NULL,
	[Status] [varchar](50) NOT NULL,
	[IdWeightRecord] [int] NULL,
	[MatchedDate] [datetime] NULL,
PRIMARY KEY CLUSTERED
(
	[IdOrphanBucket] ASC
)WITH (PAD_INDEX = OFF, STATISTICS_NORECOMPUTE = OFF, IGNORE_DUP_KEY = OFF, ALLOW_ROW_LOCKS = ON, ALLOW_PAGE_LOCKS = ON, OPTIMIZE_FOR_SEQUENTIAL_KEY = OFF) ON [PRIMARY]
) ON [PRIMARY]
GO

ALTER TABLE [dbo].[tblOrphanBuckets] ADD  DEFAULT (getdate()) FOR [CreatedDate]
GO

ALTER TABLE [dbo].[tblOrphanBuckets] ADD  DEFAULT ('Pending') FOR [Status]
GO