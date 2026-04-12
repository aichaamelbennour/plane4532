def get_comprehensive_wilayas():
    base = load_data('data_communes_algeria.json')
    if not base: return []
    
    wilayas = base.get('wilayas', [])
    zone_map = {}
    
    # تحميل المناطق الحرارية
    for z_file, z_name in [
        ('communes_zone_A.json', 'A'),
        ('communes_zone_A1.json', 'A1'),
        ('communes_zone_B.json', 'B'),
        ('communes_zone_C.json', 'C')
    ]:
        data = load_data(z_file)
        if data:
            for item in data:
                if 'id' in item:
                    zone_map[item['id']] = z_name

    # ربط البلديات بالمناطق
    for w in wilayas:
        for d in w.get('dairas', []):
            for c in d.get('communes', []):
                c['zone'] = zone_map.get(c['id'], 'A')

    return wilayas
