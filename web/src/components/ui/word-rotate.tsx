import * as React from "react";
import { AnimatePresence, motion } from "motion/react";
import { cn } from "@/lib/utils";

export interface WordRotateProps {
  /** Words to cycle through (shown one at a time). */
  words: string[];
  /** Ms each word is shown before advancing. @default 2000 */
  duration?: number;
  className?: string;
}

export function WordRotate({ words, className, duration = 2000 }: WordRotateProps) {
  const [index, setIndex] = React.useState(0);

  React.useEffect(() => {
    if (words.length === 0) return;
    const timeoutId = window.setTimeout(() => {
      setIndex((i) => (i + 1) % words.length);
    }, duration);
    return () => window.clearTimeout(timeoutId);
  }, [index, duration, words]);

  if (words.length === 0) return null;

  return (
    <span className="inline-block min-h-[1.2em] min-w-[5.5ch] align-baseline text-left sm:min-w-[7ch]">
      <AnimatePresence mode="wait">
        <motion.span
          key={words[index]}
          initial={{ opacity: 0, y: 16 }}
          animate={{ opacity: 1, y: 0 }}
          exit={{ opacity: 0, y: -16 }}
          transition={{ duration: 0.22, ease: "easeInOut" }}
          className={cn("inline-block", className)}
        >
          {words[index]}
        </motion.span>
      </AnimatePresence>
    </span>
  );
}
