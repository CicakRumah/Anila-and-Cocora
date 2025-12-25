import glob
import os
import re
import subprocess


def main():
    episodes = range(1, 9)  # 1 to 8

    for i in episodes:
        ep_str = f"{i:02d}"

        # Find MKV in final/
        # Matches ...S01E01... but excludes ...S01E01v2... to prevent re-processing issues if run multiple times
        mkv_pattern = f"final/*S01E{ep_str}*.mkv"
        mkvs = glob.glob(mkv_pattern)

        # Filter to ensure we get the original, not the v2 if it exists
        mkvs = [f for f in mkvs if f"S01E{ep_str}v2" not in os.path.basename(f)]

        if not mkvs:
            print(f"MKV for Episode {ep_str} not found in final/")
            continue

        input_mkv = mkvs[0]

        # Find ASS files in Episode XX/
        ass_dir = f"Episode {ep_str}"
        en_ass_pattern = f"{ass_dir}/*S01E{ep_str}*.en.ass"
        id_ass_pattern = f"{ass_dir}/*S01E{ep_str}*.id.ass"

        en_ass_files = glob.glob(en_ass_pattern)
        id_ass_files = glob.glob(id_ass_pattern)

        if not en_ass_files or not id_ass_files:
            print(f"Subtitle files for Episode {ep_str} not found in {ass_dir}/")
            continue

        en_ass_file = en_ass_files[0]
        id_ass_file = id_ass_files[0]

        # Construct output filename
        # Replace S01EXX with S01EXXv2
        output_mkv = input_mkv.replace(f"S01E{ep_str}", f"S01E{ep_str}v2")
        # Remove CRC (e.g., [843B80E3])
        output_mkv = re.sub(r"\[[0-9A-F]{8}\]\.mkv$", ".mkv", output_mkv)

        print(f"Processing Episode {ep_str}...")
        print(f"  Input: {input_mkv}")
        print(f"  En Sub: {en_ass_file}")
        print(f"  Id Sub: {id_ass_file}")
        print(f"  Output: {output_mkv}")

        cmd = [
            "mkvmerge",
            "-o",
            output_mkv,
            "--no-subtitles",
            input_mkv,
            "--language",
            "0:en",
            "--track-name",
            "0:English [Dialogue & Signs (geckyzz)]",
            en_ass_file,
            "--language",
            "0:id",
            "--track-name",
            "0:Indonesian (bahasa Indonesia) [Dialog & Markah (geckyzz)]",
            id_ass_file,
        ]

        try:
            subprocess.run(cmd, capture_output=True, text=True, check=True)
            print("  Success.")
        except subprocess.CalledProcessError as e:
            print(f"  Error processing Episode {ep_str}:")
            print(e.stderr)


if __name__ == "__main__":
    main()
