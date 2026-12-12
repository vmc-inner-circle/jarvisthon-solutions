const nextConfig = {
  reactStrictMode: true,
  // 배포 화면에서 에러 위치 보려고 켰다
  productionBrowserSourceMaps: true,
  images: { domains: ['vibe-pm.supabase.example'] },
};

export default nextConfig;
