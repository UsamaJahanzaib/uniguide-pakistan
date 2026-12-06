import { z } from 'zod';

export const loginFormSchema = z.object({
  email: z.string().trim().email('Enter a valid email address.'),
  password: z.string().min(8, 'Password must be at least 8 characters.'),
  totp_code: z
    .string()
    .trim()
    .regex(/^(\d{6})?$/, 'TOTP code must be 6 digits.')
    .optional(),
});

export type LoginFormValues = z.infer<typeof loginFormSchema>;
