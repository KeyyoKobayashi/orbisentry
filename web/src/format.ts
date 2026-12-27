export function bytes(n: number | null): string {
  if (n === null) return 'Unavailable';
  if (n >= 2 ** 40) return (n / 2 ** 40).toFixed(1) + ' TiB';
  if (n >= 2 ** 30) return (n / 2 ** 30).toFixed(1) + ' GiB';
  if (n >= 2 ** 20) return (n / 2 ** 20).toFixed(1) + ' MiB';
  return (n / 1024).toFixed(1) + ' KiB';
}

export function duration(seconds: number): string {
  const minutes = Math.max(0, Math.floor(seconds / 60));
  return Math.floor(minutes / 1440) + 'd ' + Math.floor(minutes % 1440 / 60) + 'h ' + minutes % 60 + 'm';
}
