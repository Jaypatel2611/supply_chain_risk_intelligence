'use client'
import Image from "next/image";
import worldMapImage from "@/public/hero4.png"
import {instrument}  from "@/lib/fonts"
import {motion} from 'motion/react'

export default function FeatureGrid() {
  return (
    <div className="bg-white w-full h-100vh px-4 md:px-12 py-16">
      <div className="grid grid-cols-4 grid-rows-3 gap-4 max-w-7xl mx-auto w-full">

        <div className="col-span-3 row-span-3 bg-neutral-50 border border-neutral-200 rounded-2xl p-6 flex items-center justify-center">
          <div className="h-full w-full flex">
            <div className="w-[70%] h-full  relative overflow-hidden">
              <Image
                src={worldMapImage}
                alt="World map with supplier network"
                fill
                className="object-cover grayscale hover:grayscale-0 transition-all ease-out"
              />
            </div>
          
            <div className="w-[30%] bg-white/20 border border-neutral-200 rounded-sm h-[70%] flex flex-col items-start justify-start p-6 gap-2">
              <h3 className={`${instrument.className} text-2xl text-neutral-900`}>
                Global visibility
              </h3>
              <p className="text-sm text-neutral-500">
                Track every supplier, every region, in one live view.
              </p>
              <div className="flex items-center gap-2 mt-2">
                  <span className="w-1.5 h-1.5 rounded-full bg-blue-500" />
                  <span className="text-xs text-black">190+ suppliers monitored</span>
              </div>
              <div className="flex items-center gap-2 mt-2">
                  <span className="w-1.5 h-1.5 rounded-full bg-blue-500" />
                  <span className="text-xs text-black">Live supplier status</span>
              </div>
              <div className="flex items-center gap-2 mt-2">
                  <span className="w-1.5 h-1.5 rounded-full bg-blue-500" />
                  <span className="text-xs text-black">Automatic delay detection</span>
              </div>
            </div>
          </div>
        </div>

        <div className="col-span-1 row-span-2 bg-neutral-100 rounded-2xl p-6 flex flex-col justify-between">
          <div className = "w-full h-full">
          <span className="text-2xl uppercase tracking-wide text-neutral-400">
            Performance
          </span>
        
          <div>
            <p className={`${instrument.className} text-9xl text-neutral-900 leading-none`}>
              94%
            </p>
            <p className="text-sm text-neutral-800 mt-3 max-w-[16ch]">
              on-time delivery rate across all monitored suppliers
            </p>
          </div>
        
          <div className="flex items-center gap-2">
            <span className="w-1.5 h-1.5 rounded-full bg-green-500 animate-pulse" />
            <span className="text-xs text-neutral-800">up 2% this quarter</span>
            </div>
          </div>
        </div>

        <div className="col-span-1 row-span-1 bg-neutral-50 border border-neutral-200 rounded-2xl p-6 flex flex-col justify-between">
          <div className="flex items-center justify-between">
            <span className="text-xs uppercase tracking-wide text-neutral-800">
              Alerts
            </span>
            <span className="relative flex h-2 w-2">
              <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-amber-400 opacity-75" />
              <span className="relative inline-flex rounded-full h-2 w-2 bg-blue-500" />
            </span>
          </div>
        
          <div className="bg-white border border-neutral-200 rounded-xl px-3 py-2.5 mt-3">
            <div className="flex items-start gap-2.5">
              <span className="w-1.5 h-1.5 rounded-full bg-blue-500 mt-1.5" />
              <div className="min-w-0">
                <p className="text-sm text-neutral-900 truncate">
                  Port congestion — Rotterdam
                </p>
                <p className="text-xs text-neutral-800 mt-0.5">
                  2 hours ago
                </p>
              </div>
            </div>
          </div>
        
          <p className="text-xs text-neutral-800 mt-3">
            Know the moment risk crosses your threshold.
          </p>
        </div>

        <div className="col-span-4 bg-neutral-50 border border-neutral-200 rounded-2xl p-6 flex items-center justify-between overflow-hidden">
          <div className="max-w-sm">
            <h3 className="text-2xl font-medium text-neutral-900 mb-3">
              Predictive signals
            </h3>
        
            <p className="text-neutral-500 leading-relaxed">
              Catch disruptions forming days before they hit your supply chain.
            </p>
          </div>
      
          <div className="w-[420px] h-[120px] flex items-center justify-center">
            <svg
              viewBox="0 0 420 120"
              className="w-full h-full overflow-visible"
              fill="none"
            >
              <defs>
                <filter id="glow">
                  <feGaussianBlur stdDeviation="3" result="blur" />
                  <feMerge>
                    <feMergeNode in="blur" />
                    <feMergeNode in="SourceGraphic" />
                  </feMerge>
                </filter>
              </defs>
              <motion.path
                d="M10 95
                   C70 92 95 78 130 82
                   C170 88 200 55 240 58
                   C285 60 320 35 360 32
                   C385 30 400 18 410 12"
                stroke="#3B82F6"
                strokeWidth="2"
                strokeLinecap="round"
                fill="none"
                initial={{ pathLength: 0 }}
                animate={{ pathLength: 1 }}
                transition={{
                  duration: 2,
                  ease: "easeInOut",
                }}
              />
              {[
                { x: 130, y: 82, delay: 0.5 },
                { x: 240, y: 58, delay: 1 },
                { x: 360, y: 32, delay: 1.5 },
              ].map((point, i) => (
                <motion.g
                  key={i}
                  filter="url(#glow)"
                  animate={{
                    scale: [1, 1.25, 1],
                    opacity: [0.8, 1, 0.8],
                  }}
                  transition={{
                    duration: 2,
                    repeat: Infinity,
                    delay: point.delay,
                  }}
                  style={{
                    transformOrigin: `${point.x}px ${point.y}px`,
                  }}
                >
                  <circle
                    cx={point.x}
                    cy={point.y}
                    r="6"
                    fill="#60A5FA"
                    fillOpacity=".18"
                  />
                  <circle
                    cx={point.x}
                    cy={point.y}
                    r="3.5"
                    fill="#3B82F6"
                  />
                </motion.g>
              ))}
            </svg>
          </div>
        </div>

      </div>
    </div>
  )
}