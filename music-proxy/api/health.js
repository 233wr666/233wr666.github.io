import { handleProxyRequest } from '../core.mjs';

export const config = { runtime: 'edge' };

export default async function handler(request) {
  return handleProxyRequest(request, process.env);
}
