'use client'
import React, { use, useEffect, useId } from "react";
import {motion, MotionValue,  useMotionValue, useSpring, useTransform , } from "motion/react"
import { svg } from "motion/react-m"
import { Instrument_Serif, Source_Serif_4, Inter } from "next/font/google";
import { cn } from "@/lib/utils";

const sourceSerif = Source_Serif_4({
    subsets: ["latin"],
    weight : "variable",
})

const gradients = [
  "radial-gradient(100vmax, rgba(0,0,0,0) 54.81%, rgb(56,189,248) 60.098%, rgba(45,212,191,0.5) 62.983%, rgb(37,99,235) 68.5%, rgb(30,64,175) 80%, rgb(23,37,84) 90%, rgb(15,23,42) 93%, rgb(86,86,86) 97%, rgba(0,0,0,0) 100%)",
  "radial-gradient(100vmax, rgba(0,0,0,0) 54.81%, rgb(45,212,191) 60.098%, rgba(56,189,248,0.5) 62.983%, rgb(23,37,84) 68.5%, rgb(37,99,235) 80%, rgb(15,23,42) 90%, rgb(30,64,175) 93%, rgb(86,86,86) 97%, rgba(0,0,0,0) 100%)",
  "radial-gradient(100vmax, rgba(0,0,0,0) 54.81%, rgb(37,99,235) 60.098%, rgba(23,37,84,0.5) 62.983%, rgb(56,189,248) 68.5%, rgb(45,212,191) 80%, rgb(15,23,42) 90%, rgb(30,64,175) 93%, rgb(86,86,86) 97%, rgba(0,0,0,0) 100%)",
]


export default function DiaBrowser() {
    const workFn = () => {
        const chars = [..."notices"];
        return(
            <>
            {chars.map((char , index) => (
                <motion.span
                    key = {`${char}-${index}`}
                    className = {cn('inline-block tracking-tighter text-black',sourceSerif.className)}
                    initial = {{
                        fontWeight : 400
                    }}
                    animate = {{
                        fontWeight : [400,700,400]
                    }}
                    transition = {{
                        duration : 2,
                        ease : "easeOut",
                        delay : index * 0.2,
                        repeat : Infinity,
                        repeatDelay : 2,
                    }}
                    >
                        {char}
                </motion.span>
            ))}
            </>
        )
    }
    return(
        <section className = 'h-screen w-full bg-white pt-84 overflow-hidden'> 
            <Nav />
            <div className = "absolute inset-0 z-0 overflow-hidden">
                <FloatingItems />
             <Gradient />
             <Arc />
            </div>
            <div className = "relative z-10 w-full max-w-5xl mx-auto flex flex-col items-center justify-center overflow-hidden">
              <h1 className = {cn("text-8xl text-neutral-700 text-center tracking-tight py-2")}>
                A system that <br/> {workFn()} <br/> first.
              </h1>
              <p className = "text-center max-w-sm mx-auto mt-16 text-neutral-500 text-xl font-medium">
                tracks every supplier in real time, so disruptions get caught before they cost you.
              </p>
              <button className = "w-72 px-4 py-4 rounded-2xl bg-black text-white text-lg font-medium mt-8 shadow-[0px_0px_80px_0px_var(--color-blue-200),0px_1px_0px_0px_var(--color-neutral-500)_inset]">See it in action</button>
            </div>
        </section>
    )
}

const Nav = () => {
   return  <nav className = "flex items-center justify-center gap-4 fixed inset-x-0 w-fit top-8 p-2 rounded-2xl bg-white border border-neutral-200 shadow-lg z-50 mx-auto max-w-5xl">
    <Logo />
    <a href = '#' className = 'text-base font-medium text-neutral-700'>Features</a>
     <a href = '#' className = 'text-base font-medium text-neutral-700'>How it works</a>
      <a href = '#' className = 'text-base font-medium text-neutral-700 mr-4'>Testimonials</a>
   </nav>
}

const Logo = () => {
    return(
        <svg className="size-10" width="48" height="48" viewBox="0 0 48 48" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M14.5801 35.7943C17.4786 34.5305 20.7394 33.5261 24 33.569C27.2606 33.5261 30.5214 34.5305 33.4199 35.7943C34.3559 36.2024 35.4837 36.0092 36.0536 35.162C37.9073 32.4065 38.9174 29.228 38.7105 25.8191C38.2623 18.4987 32.3584 12.5394 25.0435 12.0359C24.6932 12.0118 24.3452 12 24 12C23.6548 12 23.3068 12.0118 22.9565 12.0359C15.6416 12.5394 9.73766 18.4987 9.28947 25.8191C9.08257 29.228 10.0927 32.4065 11.9464 35.162C12.5163 36.0092 13.6441 36.2024 14.5801 35.7943Z" fill="currentColor">
                </path>
        </svg>   
    )
}

const Gradient = () => {
  const [index, setIndex] = React.useState(0)

  useEffect(() => {
    const interval = setInterval(() => {
      setIndex((prev) => (prev + 1) % gradients.length)
    }, 4000)
    return () => clearInterval(interval)
  }, [])

  return (
    <div className="absolute left-1/2 -translate-x-1/2 -translate-y-1/2 scale-102 top-[calc(65vmax+200px)] h-[210vmax] w-[210vmax] blur-[40px]">
      {gradients.map((gradient, i) => (
        <motion.div
          key={i}
          className="absolute inset-0"
          style={{ backgroundImage: gradient }}
          animate={{ opacity: index === i ? 1 : 0 }}
          transition={{ duration: 2, ease: "easeInOut" }}
        />
      ))}
    </div>
  )
}

const Arc = () => {
    return <div className = "absolute top-[200px] left-1/2 aspect-square -translate-x-1/2 rounded-full bg-white w-[130vmax]"></div>
}
const CONFIG = {
    stiffness : 90,
    damping : 18,
    mass : 0.12,
}

const FloatingItems = () => {
    const targetX = useMotionValue(0);
    const targetY = useMotionValue(0);

    const springX = useSpring(targetX, CONFIG);
    const springY = useSpring(targetY, CONFIG);

    useEffect(() => {
         const onMouseMove = (e : MouseEvent) => {
            const width = window.innerWidth || 1;
            const height = window.innerHeight || 1;

        const xSet = (e.clientX / width * 2 - 1) * 80;
        const ySet = (e.clientY / height * 2 - 1) * 80;

        targetX.set(xSet);
        targetY.set(ySet);
    }
    window.addEventListener("mousemove", onMouseMove);

    return () => {
        window.removeEventListener("mousemove", onMouseMove);
         }
        
    } , [targetX, targetY])
    return(
        <div className = "absolute inset-0 z-50">
          <FloatingCard className = "top-80 right-60" springX={springX} springY={springY} depth = {0.1} title= "Supplier delay detected in Vietnam" description="Shipment risk raised to Medium — 2 days ago" />
          <FloatingCard className = "top-72 left-32" springX={springX} springY={springY} depth = {0.1}  title= "Port congestion easing in Rotterdam" description="Risk lowered to Low — 6 hours ago" />
          <FloatingCard className = "bottom-40 right-32" springX={springX} springY={springY} depth = {0.4}  title= "New tariff signal flagged" description="12 active suppliers affected" />
          <FloatingCard className = "bottom-40 left-32" springX={springX} springY={springY} depth = {0.4}  title= "On-time delivery holding steady" description="94% this month, up 2%" />
        </div>
    )
}

const FloatingCard = ({className, springX, springY , depth = 1 , title , description} : {className ?: string, springX: MotionValue<number>, springY: MotionValue<number> , depth : number, title: string, description: string}) => {
    const id = useId();
    const valueX = useTransform(springX , (v) => v * depth);
    const valueY = useTransform(springY , (v) => v * depth);
    return(
        <motion.div
        layoutId = {`floating-item-${id}`}
        whileHover = "animate"
        style = {{
            x : valueX,
            y : valueY,
        }}
        initial = "initial"
        className = {cn("absolute  p-6 rounded-xl bg-white/50 backdrop-blur-sm shadow-md shadow-black/5 border border-neutral-200 z-50 will-change-transform", className)}
        >
          <p className = "text-lg text-neutral-800 font-medium">{title}</p>
            <motion.div
            variants = {{
                initial : {
                    opacity : 0,
                    height : 0
                },
                animate : {
                    opacity : 1,
                    height : "auto"
                }
            }}
            transition = {{
                duration : 0.2,
                ease : "easeOut",
            }}
            className = "overflow-hidden"
            >
                <p className = "text-sm max-w-60 text-neutral-800 mt-2">
                    {" "}
                   {description}
                </p>
            </motion.div>
        </motion.div>
    )
}