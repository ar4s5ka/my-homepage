import type { APIRoute } from 'astro';
import { weatherResponse } from '../../server/openmeteo';

// Keep the homepage static; only this endpoint runs on Vercel for each cache miss.
export const prerender = false;

export const GET: APIRoute = () => weatherResponse();
