import matplotlib.pyplot as plt
import numpy as np
from dss import dss

# ================= 1. CẤU HÌNH ĐẦU VÀO =================
# ================= 1. CẤU HÌNH ĐẦU VÀO 
DSS_FILE = r"C:\Users\AD\Documents\LAB\A_BLV_combine\opendss\dss_files\Master.dss"

def plot_load_voltage_heatmap(n):
    """
    Hàm vẽ đồ thị nhiệt điện áp theo vị trí phụ tải.
    Input: n (Số giờ mô phỏng)
    """
    print(f"Đang chạy mô phỏng đến giờ thứ {n}...")
    
    # Khởi tạo và nạp lưới
    dss.Text.Command = "Clear"
    dss.Text.Command = f'Compile "{DSS_FILE}"'
    
    # Thiết lập số giờ chạy và ép đồng hồ nội bộ về 0
    dss.Text.Command = f"Set Mode=Yearly Number={n} StepSize=1h"
    dss.Text.Command = "Set Hour=0"
    
    # Giải mạch
    dss.ActiveCircuit.Solution.Solve()

    if not dss.ActiveCircuit.Solution.Converged:
        print(f"Lỗi: Lưới không hội tụ tại giờ thứ {n}!")
        return

    # Khởi tạo khung đồ thị (Rộng 14, Cao 8)
    fig, ax = plt.subplots(figsize=(14, 8))
    
    all_x, all_y = [], []

    # --- LỚP 1: VẼ MỜ CÁC ĐƯỜNG DÂY LÀM NỀN (Tùy chọn nhưng nên có) ---
    line_idx = dss.ActiveCircuit.Lines.First
    while line_idx > 0:
        bus1 = dss.ActiveCircuit.Lines.Bus1.split('.')[0]
        bus2 = dss.ActiveCircuit.Lines.Bus2.split('.')[0]
        
        dss.ActiveCircuit.SetActiveBus(bus1)
        x1, y1 = dss.ActiveCircuit.Buses.x, dss.ActiveCircuit.Buses.y
        dss.ActiveCircuit.SetActiveBus(bus2)
        x2, y2 = dss.ActiveCircuit.Buses.x, dss.ActiveCircuit.Buses.y
        
        if (x1 != 0 or y1 != 0) and (x2 != 0 or y2 != 0):
            ax.plot([x1, x2], [y1, y2], color='#bdc3c7', linewidth=1, alpha=0.5, zorder=1)
            all_x.extend([x1, x2])
            all_y.extend([y1, y2])
            
        line_idx = dss.ActiveCircuit.Lines.Next

    # --- LỚP 2: LẤY TỌA ĐỘ VÀ ĐIỆN ÁP CỦA RIÊNG CÁC PHỤ TẢI ---
    load_x, load_y, load_v = [], [], []
    
    load_idx = dss.ActiveCircuit.Loads.First
    while load_idx > 0:
        bus_name = dss.ActiveCircuit.ActiveCktElement.BusNames[0].split('.')[0]
        dss.ActiveCircuit.SetActiveBus(bus_name)
        
        x = dss.ActiveCircuit.Buses.x
        y = dss.ActiveCircuit.Buses.y
        
        if x != 0 or y != 0:
            v_pu_array = dss.ActiveCircuit.Buses.puVmagAngle
            if len(v_pu_array) > 0:
                # Lấy trung bình 3 pha nếu là tải 3 pha, hoặc lấy pha 1 nếu tải 1 pha
                if len(v_pu_array) >= 6:
                    v_avg = (v_pu_array[0] + v_pu_array[2] + v_pu_array[4]) / 3
                else:
                    v_avg = v_pu_array[0]
                
                load_x.append(x)
                load_y.append(y)
                load_v.append(v_avg)
                
        load_idx = dss.ActiveCircuit.Loads.Next

    # --- LỚP 3: VẼ CHẤM HEATMAP CHO PHỤ TẢI ---
    if load_x:
        sc = ax.scatter(load_x, load_y, c=load_v, cmap='jet', vmin=0.95, vmax=1.05, 
                        s=60, edgecolors='black', linewidths=0.5, zorder=2)
        
        # Thêm dải màu (Colorbar)
        cbar = plt.colorbar(sc, pad=0.02, shrink=0.85, ax=ax)
        cbar.set_label('Điện áp (pu)', rotation=270, labelpad=15, fontweight='bold')

    # --- ĐỊNH DẠNG ĐỒ THỊ ---
    # Tắt hiển thị tọa độ dạng số mũ (e2)
    ax.ticklabel_format(useOffset=False, style='plain')
    
    # Tên đồ thị theo đúng format bạn yêu cầu
    plt.title(f"Đồ thị nhiệt điện áp tại giờ thứ {n}", fontsize=16, fontweight='bold', pad=15)
    
    plt.xlabel("Kinh độ (Longitude)", labelpad=10, fontweight='bold')
    plt.ylabel("Vĩ độ (Latitude)", labelpad=10, fontweight='bold')
    plt.grid(True, linestyle=':', alpha=0.4)

    # Cắt gọn lề đồ thị (Tự động canh lề theo tọa độ đã vẽ)
    if all_x and all_y:
        x_min, x_max = min(all_x), max(all_x)
        y_min, y_max = min(all_y), max(all_y)
        x_pad, y_pad = (x_max - x_min) * 0.03, (y_max - y_min) * 0.03
        ax.set_xlim(x_min - x_pad, x_max + x_pad)
        ax.set_ylim(y_min - y_pad, y_max + y_pad)

    ax.set_aspect('equal', adjustable='box')
    plt.tight_layout(pad=2.0)
    
    print("Vẽ đồ thị hoàn tất!")
    plt.show()

if __name__ == "__main__":
    # ===== BẠN CHỈ CẦN THAY ĐỔI SỐ GIỜ (n) Ở ĐÂY =====
    n = 709
    plot_load_voltage_heatmap(n)