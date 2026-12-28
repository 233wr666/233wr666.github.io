import { handleProxyRequest } from './core.mjs';

export default {
  async fetch(request, env) {
    return handleProxyRequest(request, env);
  },
};
