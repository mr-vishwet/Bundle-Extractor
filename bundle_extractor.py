import os
import subprocess
import shutil
import zipfile
import time
from datetime import timedelta

def log_step(step_num, total_steps, message):
    print(f"[{step_num}/{total_steps}] {message}")

def log_result(success=True, message=""):
    prefix = "[OK] " if success else "[ERROR] "
    print(prefix + message)

def extract_apk(aab_file, tag_value, output_dir="outputs"):
    """
    Extracts a universal APK from an AAB using bundletool,
    renames .apks to .zip, extracts the contents, and checks for universal.apk.
    """
    total_steps = 5
    start_time = time.time()

    # Get script directory
    script_dir = os.path.dirname(os.path.abspath(__file__))
    bundletool_jar = os.path.join(script_dir, "bundletool.jar")

    if not os.path.exists(bundletool_jar):
        log_result(False, f"bundletool.jar not found in {script_dir}")
        return None

    os.makedirs(output_dir, exist_ok=True)

    apks_file = os.path.join(output_dir, f"tag_{tag_value}.apks")
    zip_file = apks_file.replace(".apks", ".zip")
    extracted_apk_folder = os.path.join(output_dir, f"{tag_value}")
    extracted_apk = os.path.join(extracted_apk_folder, "universal.apk")

    try:
        # Step 1: Build .apks
        log_step(1, total_steps, "Building .apks from AAB...")
        step_start = time.time()
        command = [
            "java", "-jar", bundletool_jar,
            "build-apks",
            "--bundle", aab_file,
            "--output", apks_file,
            "--mode", "universal"
        ]
        subprocess.run(command, check=True)
        log_result(True, f".apks generated at {apks_file} ({round(time.time() - step_start, 2)}s)")

        # Step 2: Rename to .zip
        log_step(2, total_steps, "Renaming .apks to .zip...")
        step_start = time.time()
        if os.path.exists(zip_file):
            os.remove(zip_file)
        shutil.move(apks_file, zip_file)
        log_result(True, f"Renamed to {zip_file} ({round(time.time() - step_start, 2)}s)")

        # Step 3: Create output folder
        log_step(3, total_steps, f"Creating folder '{extracted_apk_folder}' for extraction...")
        step_start = time.time()
        os.makedirs(extracted_apk_folder, exist_ok=True)
        log_result(True, f"Folder ready ({round(time.time() - step_start, 2)}s)")

        # Step 4: Extract .zip
        log_step(4, total_steps, f"Extracting {zip_file}...")
        step_start = time.time()
        with zipfile.ZipFile(zip_file, 'r') as zip_ref:
            zip_ref.extractall(extracted_apk_folder)
        log_result(True, f"Extraction complete ({round(time.time() - step_start, 2)}s)")

        # Step 5: Check for universal.apk
        log_step(5, total_steps, "Checking for universal.apk...")
        step_start = time.time()
        if os.path.exists(extracted_apk):
            log_result(True, f"APK located at {extracted_apk} ({round(time.time() - step_start, 2)}s)")
            print(f"[DONE] Total time taken: {str(timedelta(seconds=int(time.time() - start_time)))}")
            return extracted_apk
        else:
            log_result(False, "universal.apk not found after extraction.")
            print(f"[FAIL] APK extraction failed.")
            return None

    except subprocess.CalledProcessError as e:
        log_result(False, f"Bundletool error: {e}")
        return None
    except zipfile.BadZipFile:
        log_result(False, f"Invalid .zip format in {zip_file}")
        return None
    except Exception as ex:
        log_result(False, f"Unexpected error: {str(ex)}")
        return None


# --- Entry Point ---
if __name__ == "__main__":
    aab_file = r"bundles/Bright_v4.0.0.aab"
    tag = "Bright_v_4_0_0"
    print(">>> Extracting APK from AAB bundle...")
    apk_path = extract_apk(aab_file, tag)

    if apk_path:
        print(f"\n[SUCCESS] Final APK is ready at: {apk_path}")
    else:
        print("\n[FAILURE] APK extraction did not complete.")
        
