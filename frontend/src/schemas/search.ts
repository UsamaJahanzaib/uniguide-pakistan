import { z } from 'zod';

export const universitySearchSchema = z.object({
  q: z.string().trim().max(120).optional(),
  sector: z.enum(['public', 'private']).optional(),
  province: z.string().trim().max(60).optional(),
  city: z.string().trim().max(80).optional(),
  institution_type: z.string().trim().max(60).optional(),
  sort: z.enum(['canonical_name', 'city']).default('canonical_name'),
  page: z.number().int().min(1).default(1),
  page_size: z.number().int().min(1).max(100).default(20),
});

export type UniversitySearchParams = z.infer<typeof universitySearchSchema>;

export const programSearchSchema = z.object({
  q: z.string().trim().max(120).optional(),
  institution_id: z.string().uuid().optional(),
  campus_id: z.string().uuid().optional(),
  level: z.string().trim().max(40).optional(),
  mode: z.string().trim().max(40).optional(),
  discipline_broad: z.string().trim().max(80).optional(),
  page: z.number().int().min(1).default(1),
  page_size: z.number().int().min(1).max(100).default(20),
});

export type ProgramSearchParams = z.infer<typeof programSearchSchema>;

export const admissionSearchSchema = z.object({
  scope: z.enum(['current', 'historical', 'all']).default('current'),
  institution_id: z.string().uuid().optional(),
  page: z.number().int().min(1).default(1),
  page_size: z.number().int().min(1).max(100).default(12),
});

export type AdmissionSearchParams = z.infer<typeof admissionSearchSchema>;

export const feeSearchSchema = z.object({
  scope: z.enum(['current', 'historical', 'all']).default('current'),
  institution_id: z.string().uuid().optional(),
  offering_id: z.string().uuid().optional(),
  currency: z.enum(['PKR', 'USD']).optional(),
  page: z.number().int().min(1).default(1),
  page_size: z.number().int().min(1).max(100).default(12),
});

export type FeeSearchParams = z.infer<typeof feeSearchSchema>;

export const scholarshipSearchSchema = z.object({
  institution_id: z.string().uuid().optional(),
  scholarship_type: z.string().trim().max(80).optional(),
  page: z.number().int().min(1).default(1),
  page_size: z.number().int().min(1).max(100).default(12),
});

export type ScholarshipSearchParams = z.infer<typeof scholarshipSearchSchema>;

export const compareUuidSchema = z.string().uuid();

export const compareSearchSchema = z.object({
  institutions: z.array(compareUuidSchema).max(3).default([]),
});

export type CompareSearchParams = z.infer<typeof compareSearchSchema>;
