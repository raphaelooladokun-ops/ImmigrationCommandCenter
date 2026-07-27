-- AlterTable
ALTER TABLE "monthly_returns" ADD COLUMN     "nigerian_junior_count" INTEGER NOT NULL DEFAULT 0,
ADD COLUMN     "nigerian_middle_count" INTEGER NOT NULL DEFAULT 0,
ADD COLUMN     "nigerian_senior_count" INTEGER NOT NULL DEFAULT 0,
ADD COLUMN     "signatory_name" TEXT,
ADD COLUMN     "signatory_position" TEXT;
