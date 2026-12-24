import { HealthStatusCard } from "@/features/health/components/health-status-card";

export default function Home() {
  return (
    <main className="flex flex-1 flex-col items-center justify-center gap-10 px-6 py-24 text-center">
      <div className="space-y-5">
        <p className="text-xs font-semibold uppercase tracking-[0.35em] text-primary">
          Aura Royale
        </p>
        <h1 className="max-w-3xl font-serif text-4xl font-semibold leading-tight text-foreground sm:text-6xl">
          Fragrance crafted for quiet luxury.
        </h1>
        <p className="mx-auto max-w-xl text-base leading-7 text-muted-foreground">
          Car perfumes, attar oils, and body sprays made to linger.
        </p>
      </div>
      <HealthStatusCard />
    </main>
  );
}
