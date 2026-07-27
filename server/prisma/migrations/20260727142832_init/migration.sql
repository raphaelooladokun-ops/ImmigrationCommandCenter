-- CreateEnum
CREATE TYPE "UserRole" AS ENUM ('officer', 'principal', 'client');

-- CreateEnum
CREATE TYPE "CertStatus" AS ENUM ('active', 'expired', 'none');

-- CreateEnum
CREATE TYPE "QuotaPositionStatus" AS ENUM ('active', 'vacated_not_freed', 'freed');

-- CreateEnum
CREATE TYPE "PersonStatus" AS ENUM ('active', 'awaiting', 'deleted');

-- CreateEnum
CREATE TYPE "PermitType" AS ENUM ('RP_A', 'RP_B', 'TWP', 'VISITOR');

-- CreateEnum
CREATE TYPE "JobSubjectType" AS ENUM ('quota_position', 'expatriate', 'company');

-- CreateEnum
CREATE TYPE "JobType" AS ENUM ('cerpac_renewal', 'regularization', 'out_of_country', 'dependant_cerpac', 'business_permit', 'establishment_grant', 'additional_grant', 'quota_renewal', 'deletion', 'monthly_quota_returns');

-- CreateEnum
CREATE TYPE "JobStage" AS ENUM ('document_collection', 'portal_upload', 'payment', 'biometrics', 'ministry_review', 'query', 'approval');

-- CreateEnum
CREATE TYPE "MonthlyReturnStatus" AS ENUM ('draft', 'filed');

-- CreateTable
CREATE TABLE "users" (
    "id" TEXT NOT NULL,
    "email" TEXT NOT NULL,
    "password_hash" TEXT NOT NULL,
    "role" "UserRole" NOT NULL,
    "full_name" TEXT NOT NULL,
    "company_id" TEXT,
    "created_at" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT "users_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "companies" (
    "id" TEXT NOT NULL,
    "name" TEXT NOT NULL,
    "rc_number" TEXT,
    "business_type" TEXT,
    "full_address" TEXT,
    "itf_status" "CertStatus" NOT NULL DEFAULT 'none',
    "itf_expiry" DATE,
    "nsitf_status" "CertStatus" NOT NULL DEFAULT 'none',
    "nsitf_expiry" DATE,
    "created_at" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updated_at" TIMESTAMP(3) NOT NULL,

    CONSTRAINT "companies_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "company_documents" (
    "id" TEXT NOT NULL,
    "company_id" TEXT NOT NULL,
    "name" TEXT NOT NULL,
    "received_at" DATE,
    "expiry_date" DATE,
    "remark" TEXT,

    CONSTRAINT "company_documents_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "quota_positions" (
    "id" TEXT NOT NULL,
    "company_id" TEXT NOT NULL,
    "role" TEXT NOT NULL,
    "quota_ref" TEXT,
    "effective_date" DATE,
    "expiry_date" DATE,
    "is_pur" BOOLEAN NOT NULL DEFAULT false,
    "status" "QuotaPositionStatus" NOT NULL DEFAULT 'active',
    "created_at" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updated_at" TIMESTAMP(3) NOT NULL,

    CONSTRAINT "quota_positions_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "understudies" (
    "id" TEXT NOT NULL,
    "quota_position_id" TEXT NOT NULL,
    "full_name" TEXT NOT NULL,
    "qualification" TEXT,

    CONSTRAINT "understudies_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "expatriates" (
    "id" TEXT NOT NULL,
    "company_id" TEXT NOT NULL,
    "quota_position_id" TEXT,
    "surname_initial" TEXT,
    "full_name" TEXT NOT NULL,
    "sex" TEXT,
    "date_of_birth" DATE,
    "nationality" TEXT,
    "passport_no" TEXT,
    "passport_expiry" DATE,
    "ecerpac_no" TEXT,
    "aliens_reg_no" TEXT,
    "biometric_no" TEXT,
    "permit_type" "PermitType",
    "cerpac_granted_date" DATE,
    "cerpac_expiry_date" DATE,
    "place_town" TEXT,
    "status" "PersonStatus" NOT NULL DEFAULT 'active',
    "created_at" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updated_at" TIMESTAMP(3) NOT NULL,

    CONSTRAINT "expatriates_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "dependants" (
    "id" TEXT NOT NULL,
    "expatriate_id" TEXT NOT NULL,
    "full_name" TEXT NOT NULL,
    "relationship" TEXT NOT NULL,
    "passport_no" TEXT,
    "passport_expiry" DATE,
    "ecerpac_no" TEXT,
    "permit_type" "PermitType",
    "granted_date" DATE,
    "expiry_date" DATE,
    "status" "PersonStatus" NOT NULL DEFAULT 'active',
    "created_at" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updated_at" TIMESTAMP(3) NOT NULL,

    CONSTRAINT "dependants_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "jobs" (
    "id" TEXT NOT NULL,
    "subject_type" "JobSubjectType" NOT NULL,
    "quota_position_id" TEXT,
    "expatriate_id" TEXT,
    "company_id" TEXT NOT NULL,
    "jobType" "JobType" NOT NULL,
    "stage" "JobStage" NOT NULL DEFAULT 'document_collection',
    "query_note" TEXT,
    "rejection_note" TEXT,
    "portal_target" TEXT,
    "fast_track" BOOLEAN NOT NULL DEFAULT false,
    "started_at" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "submitted_at" TIMESTAMP(3),
    "approved_at" TIMESTAMP(3),
    "collected_at" TIMESTAMP(3),
    "created_at" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updated_at" TIMESTAMP(3) NOT NULL,

    CONSTRAINT "jobs_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "job_stage_events" (
    "id" TEXT NOT NULL,
    "job_id" TEXT NOT NULL,
    "stage" "JobStage" NOT NULL,
    "note" TEXT,
    "entered_at" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT "job_stage_events_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "doc_items" (
    "id" TEXT NOT NULL,
    "job_id" TEXT NOT NULL,
    "name" TEXT NOT NULL,
    "received" BOOLEAN NOT NULL DEFAULT false,
    "remark" TEXT,
    "waiting_on_client" BOOLEAN NOT NULL DEFAULT false,

    CONSTRAINT "doc_items_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "monthly_returns" (
    "id" TEXT NOT NULL,
    "company_id" TEXT NOT NULL,
    "month" TEXT NOT NULL,
    "status" "MonthlyReturnStatus" NOT NULL DEFAULT 'draft',
    "generated_at" TIMESTAMP(3),
    "filed_at" TIMESTAMP(3),
    "snapshot_json" JSONB,
    "created_at" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updated_at" TIMESTAMP(3) NOT NULL,

    CONSTRAINT "monthly_returns_pkey" PRIMARY KEY ("id")
);

-- CreateIndex
CREATE UNIQUE INDEX "users_email_key" ON "users"("email");

-- CreateIndex
CREATE UNIQUE INDEX "monthly_returns_company_id_month_key" ON "monthly_returns"("company_id", "month");

-- AddForeignKey
ALTER TABLE "users" ADD CONSTRAINT "users_company_id_fkey" FOREIGN KEY ("company_id") REFERENCES "companies"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "company_documents" ADD CONSTRAINT "company_documents_company_id_fkey" FOREIGN KEY ("company_id") REFERENCES "companies"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "quota_positions" ADD CONSTRAINT "quota_positions_company_id_fkey" FOREIGN KEY ("company_id") REFERENCES "companies"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "understudies" ADD CONSTRAINT "understudies_quota_position_id_fkey" FOREIGN KEY ("quota_position_id") REFERENCES "quota_positions"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "expatriates" ADD CONSTRAINT "expatriates_company_id_fkey" FOREIGN KEY ("company_id") REFERENCES "companies"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "expatriates" ADD CONSTRAINT "expatriates_quota_position_id_fkey" FOREIGN KEY ("quota_position_id") REFERENCES "quota_positions"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "dependants" ADD CONSTRAINT "dependants_expatriate_id_fkey" FOREIGN KEY ("expatriate_id") REFERENCES "expatriates"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "jobs" ADD CONSTRAINT "jobs_quota_position_id_fkey" FOREIGN KEY ("quota_position_id") REFERENCES "quota_positions"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "jobs" ADD CONSTRAINT "jobs_expatriate_id_fkey" FOREIGN KEY ("expatriate_id") REFERENCES "expatriates"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "jobs" ADD CONSTRAINT "jobs_company_id_fkey" FOREIGN KEY ("company_id") REFERENCES "companies"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "job_stage_events" ADD CONSTRAINT "job_stage_events_job_id_fkey" FOREIGN KEY ("job_id") REFERENCES "jobs"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "doc_items" ADD CONSTRAINT "doc_items_job_id_fkey" FOREIGN KEY ("job_id") REFERENCES "jobs"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "monthly_returns" ADD CONSTRAINT "monthly_returns_company_id_fkey" FOREIGN KEY ("company_id") REFERENCES "companies"("id") ON DELETE CASCADE ON UPDATE CASCADE;
