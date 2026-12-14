"use client";

import { useMemo } from "react";
import Particles, { ParticlesProvider } from "@tsparticles/react";
import { loadSlim } from "@tsparticles/slim";
import type { Engine, ISourceOptions } from "@tsparticles/engine";
import { useTheme } from "@/components/ThemeProvider";

const initParticlesEngine = async (engine: Engine) => {
  await loadSlim(engine);
};

export function ParticleBackground() {
  const { theme } = useTheme();

  const options: ISourceOptions = useMemo(() => {
    const isDark = theme === "dark";
    return {
      fullScreen: { enable: false },
      fpsLimit: 60,
      detectRetina: true,
      interactivity: {
        detectsOn: "window",
        events: {
          onHover: {
            enable: true,
            mode: "grab",
          },
          onClick: {
            enable: true,
            mode: "push",
          },
        },
        modes: {
          grab: {
            distance: 150,
            links: {
              opacity: isDark ? 0.35 : 0.4,
            },
          },
          push: {
            quantity: 2,
          },
        },
      },
      particles: {
        color: {
          value: isDark
            ? ["#e6b88a", "#c98a4b", "#f3d9bd"]
            : ["#9f5322", "#c68b59", "#7c4220", "#d4a373"],
        },
        links: {
          color: isDark ? "#d4a373" : "#b07d52",
          distance: 145,
          enable: true,
          opacity: isDark ? 0.16 : 0.22,
          width: 1,
        },
        move: {
          direction: "none",
          enable: true,
          outModes: {
            default: "bounce",
          },
          random: true,
          speed: 0.9,
          straight: false,
        },
        number: {
          density: {
            enable: true,
            width: 1100,
            height: 800,
          },
          value: 44,
        },
        opacity: {
          value: { min: 0.25, max: 0.55 },
          animation: {
            enable: true,
            speed: 0.6,
            sync: false,
          },
        },
        shape: {
          type: "circle",
        },
        size: {
          value: { min: 2, max: 4.5 },
        },
      },
    };
  }, [theme]);

  return (
    <div
      aria-hidden="true"
      className="pointer-events-none fixed inset-0 z-0 overflow-hidden"
    >
      <ParticlesProvider init={initParticlesEngine}>
        <Particles
          id="pathpilot-particles"
          options={options}
          className="h-full w-full"
        />
      </ParticlesProvider>
    </div>
  );
}
