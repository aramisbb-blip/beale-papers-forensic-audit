def project_excavation_point():
    print("[*] Generating final location report...")
    
    instructions = {
        "Starting Point": "Property marker (Post) West of Lynchburg",
        "Bearing": "Vector 270° (Due West)",
        "Depth": "1.0 to 1.2 meters (3-4 feet)",
        "Container": "Iron Pot",
        "Custodians": "James Cole & William Miller"
    }
    
    for k, v in instructions.items():
        print(f" -> {k}: {v}")
    
    print("\n[!] NOTICE: The 'Shift Method' suggests the post could be 'TWO MILES' from the center.")

if __name__ == "__main__":
    project_excavation_point()
