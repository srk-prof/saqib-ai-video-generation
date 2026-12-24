import { Config } from "@remotion/cli/config";

// CPU-only cloud VM defaults (no CUDA / hardware GPU available)
Config.setVideoImageFormat("jpeg");
Config.setOverwriteOutput(true);
Config.setConcurrency(2);
Config.setChromiumOpenGlRenderer("swangle");
