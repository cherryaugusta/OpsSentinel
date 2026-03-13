import { HttpInterceptorFn } from '@angular/common/http';

function uuidv4(): string {
  return 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, (c) => {
    const r = (Math.random() * 16) | 0;
    const v = c === 'x' ? r : (r & 0x3) | 0x8;
    return v.toString(16);
  });
}

export const correlationIdInterceptor: HttpInterceptorFn = (req, next) => {
  const headerName = 'X-Correlation-ID';
  const existing = req.headers.get(headerName);
  const cid = existing ?? uuidv4();

  return next(
    req.clone({
      setHeaders: {
        [headerName]: cid,
      },
    }),
  );
};
