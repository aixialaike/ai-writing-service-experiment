#!/usr/bin/env python3
"""
AI写作服务订单管理系统 - 开源版本
极简设计：Python + JSON，零外部依赖
"""

import json
import sys
import os
from datetime import datetime, timedelta
from pathlib import Path
import hashlib

class AIContentService:
    """AI写作服务管理类"""
    
    def __init__(self, data_dir="data"):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)
        self.orders_file = self.data_dir / "orders.json"
        self.config_file = self.data_dir / "config.json"
        self.stats_file = self.data_dir / "statistics.json"
        self.orders = self.load_orders()
        self.config = self.load_config()
        
    def load_orders(self):
        """加载订单数据"""
        if self.orders_file.exists():
            try:
                with open(self.orders_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    if "orders" not in data:
                        data = {"orders": [], "next_id": 1}
                    if "next_id" not in data:
                        data["next_id"] = len(data.get("orders", [])) + 1
                    return data
            except (json.JSONDecodeError, FileNotFoundError):
                pass
        
        return {"orders": [], "next_id": 1}
    
    def load_config(self):
        """加载配置"""
        default_config = {
            "pricing": {
                "xiaohongshu": 3,
                "wechat": 6,
                "product": 5
            },
            "discounts": {
                "first_order": 0.6,
                "first_three": 0.8,
                "referral": 0.8
            },
            "service_types": ["xiaohongshu", "wechat", "product"],
            "delivery_time": 24,
            "free_modifications": 1,
            "daily_target": 3,
            "weekly_target": 50,
            "auto_backup": True
        }
        
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    user_config = json.load(f)
                    for key, value in user_config.items():
                        if isinstance(value, dict) and key in default_config:
                            default_config[key].update(value)
                        else:
                            default_config[key] = value
            except (json.JSONDecodeError, FileNotFoundError):
                pass
        
        return default_config
    
    def save_orders(self):
        """保存订单数据"""
        with open(self.orders_file, 'w', encoding='utf-8') as f:
            json.dump(self.orders, f, ensure_ascii=False, indent=2)
        
        if self.config.get("auto_backup", True):
            timestamp = datetime.now().strftime("%Y%m%d_%H%M")
            backup_file = self.data_dir / f"orders_backup_{timestamp}.json"
            with open(backup_file, 'w', encoding='utf-8') as f:
                json.dump(self.orders, f, ensure_ascii=False, indent=2)
    
    def save_config(self):
        """保存配置"""
        with open(self.config_file, 'w', encoding='utf-8') as f:
            json.dump(self.config, f, ensure_ascii=False, indent=2)
    
    def generate_customer_id(self, contact_info):
        """生成客户ID（隐私保护）"""
        hash_obj = hashlib.sha256(contact_info.encode())
        return hash_obj.hexdigest()[:8]
    
    def calculate_price(self, service_type, customer_id=None, is_first_order=False):
        """计算最终价格"""
        base_price = self.config["pricing"].get(service_type, 5)
        final_price = base_price
        
        if is_first_order:
            final_price *= self.config["discounts"]["first_order"]
        
        if customer_id and self.is_first_three_customer(customer_id):
            final_price *= self.config["discounts"]["first_three"]
        
        return round(final_price, 2)
    
    def is_first_three_customer(self, customer_id):
        """判断是否是前3位真实客户"""
        paid_orders = [o for o in self.orders["orders"] 
                      if o.get("status") in ["已付款", "已交付", "完成"] 
                      and o.get("customer_id") != "test"]
        
        unique_customers = []
        for order in paid_orders:
            cid = order.get("customer_id")
            if cid and cid not in unique_customers:
                unique_customers.append(cid)
        
        return customer_id in unique_customers[:3]
    
    def create_order(self, customer_name, service_type, topic, contact_info="", requirements=""):
        """创建新订单"""
        if service_type not in self.config["service_types"]:
            return {"error": f"不支持的服务类型: {service_type}"}
        
        order_id = f"DT-{datetime.now().strftime('%Y%m%d')}-{self.orders['next_id']:03d}"
        customer_id = self.generate_customer_id(contact_info or customer_name)
        
        is_first_order = not any(
            o.get("customer_id") == customer_id 
            for o in self.orders["orders"] 
            if o.get("status") in ["已付款", "已交付", "完成"]
        )
        
        price = self.calculate_price(service_type, customer_id, is_first_order)
        
        order = {
            "order_id": order_id,
            "customer_name": customer_name,
            "customer_id": customer_id,
            "contact_info": contact_info,
            "service_type": service_type,
            "topic": topic,
            "requirements": requirements,
            "status": "待确认",
            "base_price": self.config["pricing"].get(service_type, 5),
            "final_price": price,
            "discount_applied": is_first_order,
            "created_at": datetime.now().isoformat(),
            "paid_at": None,
            "payment_method": None,
            "delivered_at": None,
            "expected_delivery": (datetime.now() + timedelta(hours=self.config["delivery_time"])).isoformat(),
            "content": None,
            "feedback": None,
            "rating": None,
            "modification_count": 0,
            "communication_log": []
        }
        
        self.orders["orders"].append(order)
        self.orders["next_id"] += 1
        
        self.add_communication(order_id, "system", f"订单创建: {service_type} - {topic}", "订单创建")
        self.save_orders()
        
        return {"success": True, "order": order}
    
    def add_communication(self, order_id, sender, message, msg_type="沟通"):
        """添加沟通记录"""
        order = self.get_order(order_id)
        if order:
            if "communication_log" not in order:
                order["communication_log"] = []
            
            order["communication_log"].append({
                "time": datetime.now().isoformat(),
                "sender": sender,
                "type": msg_type,
                "message": message
            })
            self.save_orders()
            return True
        return False
    
    def get_order(self, order_id):
        """获取单个订单"""
        for order in self.orders["orders"]:
            if order["order_id"] == order_id:
                return order
        return None
    
    def list_orders(self, status_filter=None, customer_id=None):
        """列出订单"""
        orders = self.orders["orders"]
        
        if status_filter:
            orders = [o for o in orders if o["status"] == status_filter]
        
        if customer_id:
            orders = [o for o in orders if o.get("customer_id") == customer_id]
        
        return orders
    
    def update_order_status(self, order_id, new_status, notes=""):
        """更新订单状态"""
        order = self.get_order(order_id)
        if order:
            old_status = order["status"]
            order["status"] = new_status
            
            if new_status == "已付款":
                order["paid_at"] = datetime.now().isoformat()
            elif new_status == "已交付":
                order["delivered_at"] = datetime.now().isoformat()
            
            status_msg = f"状态变更: {old_status} → {new_status}"
            if notes:
                status_msg += f" | 备注: {notes}"
            self.add_communication(order_id, "system", status_msg, "状态变更")
            
            self.save_orders()
            return True
        return False
    
    def get_daily_stats(self, date_str=None):
        """获取每日统计"""
        if not date_str:
            date_str = datetime.now().strftime("%Y-%m-%d")
        
        orders = self.orders["orders"]
        day_orders = [o for o in orders if o["created_at"].startswith(date_str)]
        
        paid_orders = [o for o in day_orders if o["status"] in ["已付款", "已交付", "完成"]]
        
        stats = {
            "date": date_str,
            "total_orders": len(day_orders),
            "new_customers": len(set(o.get("customer_id", "") for o in day_orders)),
            "completed_orders": len([o for o in day_orders if o["status"] == "已交付"]),
            "paid_orders": len(paid_orders),
            "revenue": sum(o["final_price"] for o in paid_orders),
            "service_distribution": {},
            "target": self.config.get("daily_target", 3),
            "target_achievement": 0
        }
        
        for order in day_orders:
            service = order["service_type"]
            stats["service_distribution"][service] = stats["service_distribution"].get(service, 0) + 1
        
        if stats["target"] > 0:
            stats["target_achievement"] = min(100, int((stats["paid_orders"] / stats["target"]) * 100))
        
        return stats
    
    def get_weekly_stats(self):
        """获取每周统计"""
        orders = self.orders["orders"]
        
        seven_days_ago = datetime.now() - timedelta(days=7)
        week_orders = [o for o in orders if datetime.fromisoformat(o["created_at"]) > seven_days_ago]
        
        paid_orders = [o for o in week_orders if o["status"] in ["已付款", "已交付", "完成"]]
        
        stats = {
            "period": "最近7天",
            "total_orders": len(week_orders),
            "unique_customers": len(set(o.get("customer_id", "") for o in week_orders)),
            "paid_orders": len(paid_orders),
            "total_revenue": sum(o["final_price"] for o in paid_orders),
            "weekly_target": self.config.get("weekly_target", 50),
            "target_achievement": 0
        }
        
        if stats["weekly_target"] > 0:
            stats["target_achievement"] = min(100, int((stats["total_revenue"] / stats["weekly_target"]) * 100))
        
        return stats
    
    def cleanup_test_orders(self):
        """清理测试订单"""
        original_count = len(self.orders["orders"])
        self.orders["orders"] = [o for o in self.orders["orders"] 
                                if o.get("customer_id") != "test" and o.get("customer_name") != "测试客户"]
        removed = original_count - len(self.orders["orders"])
        if removed > 0:
            self.save_orders()
        return removed

def print_help():
    """打印帮助信息"""
    help_text = """
AI写作服务订单管理系统 - 开源版本
====================================

使用方法:
  python service_manager.py <命令> [参数]

命令列表:
  create <客户名> <服务类型> <主题> [联系方式] [需求]
  list [状态] [客户ID]
  get <订单ID>
  status <订单ID> <新状态> [备注]
  stats [daily|weekly]
  config
  cleanup

服务类型: xiaohongshu(3元), wechat(6元), product(5元)
状态: 待确认, 已付款, 制作中, 已交付, 完成, 修改中

示例:
  python service_manager.py create "张三" xiaohongshu "夏日防晒"
  python service_manager.py list
  python service_manager.py stats daily
    """
    print(help_text)

def main():
    """主函数"""
    if len(sys.argv) < 2:
        print_help()
        return
    
    service = AIContentService()
    command = sys.argv[1]
    
    try:
        if command == "create":
            if len(sys.argv) < 5:
                print("错误: 需要客户名、服务类型和主题")
                return
            
            customer = sys.argv[2]
            service_type = sys.argv[3]
            topic = sys.argv[4]
            contact = sys.argv[5] if len(sys.argv) > 5 else ""
            requirements = sys.argv[6] if len(sys.argv) > 6 else ""
            
            result = service.create_order(customer, service_type, topic, contact, requirements)
            if "error" in result:
                print(f"错误: {result['error']}")
            else:
                order = result["order"]
                print(f"✅ 订单创建成功: {order['order_id']}")
                print(f"   客户: {order['customer_name']}")
                print(f"   服务: {order['service_type']}")
                print(f"   主题: {order['topic']}")
                print(f"   价格: {order['final_price']}元")
                print(f"   状态: {order['status']}")
                
        elif command == "list":
            status_filter = sys.argv[2] if len(sys.argv) > 2 else None
            customer_filter = sys.argv[3] if len(sys.argv) > 3 else None
            
            orders = service.list_orders(status_filter, customer_filter)
            
            if not orders:
                print("暂无订单")
                return
            
            print(f"订单列表 ({len(orders)}个):")
            for order in orders:
                status_icon = {
                    "待确认": "🟡", "已付款": "🟢", "制作中": "🔵",
                    "已交付": "✅", "完成": "🏆", "修改中": "🔄"
                }.get(order["status"], "⚪")
                
                print(f"{status_icon} {order['order_id']}: {order['customer_name']} - {order['service_type']}")
                print(f"   主题: {order['topic'][:30]}{'...' if len(order['topic']) > 30 else ''}")
                print(f"   价格: {order['final_price']}元 | 状态: {order['status']}")
                print()
                
        elif command == "get":
            if len(sys.argv) < 3:
                print("错误: 需要订单ID")
                return
            
            order_id = sys.argv[2]
            order = service.get_order(order_id)
            
            if order:
                print(f"📋 订单详情: {order['order_id']}")
                print(f"   客户: {order['customer_name']}")
                print(f"   服务: {order['service_type']}")
                print(f"   主题: {order['topic']}")
                print(f"   状态: {order['status']}")
                print(f"   价格: {order['final_price']}元")
                print(f"   创建时间: {order['created_at'][:16]}")
                
                if order.get('paid_at'):
                    print(f"   支付时间: {order['paid_at'][:16]}")
                
                if order.get('communication_log'):
                    print(f"   沟通记录: {len(order['communication_log'])}条")
            else:
                print(f"订单 {order_id} 不存在")
                
        elif command == "status":
            if len(sys.argv) < 4:
                print("错误: 需要订单ID和新状态")
                return
            
            order_id = sys.argv[2]
            new_status = sys.argv[3]
            notes = sys.argv[4] if len(sys.argv) > 4 else ""
            
            if service.update_order_status(order_id, new_status, notes):
                print(f"✅ 订单 {order_id} 状态已更新为: {new_status}")
            else:
                print(f"❌ 订单 {order_id} 不存在")
                
        elif command == "stats":
            mode = sys.argv[2] if len(sys.argv) > 2 else "daily"
            
            if mode == "daily":
                stats = service.get_daily_stats()
                print(f"📊 每日统计 ({stats['date']})")
                print(f"   总订单: {stats['total_orders']}个")
                print(f"   新客户: {stats['new_customers']}位")
                print(f"   已支付: {stats['paid_orders']}个")
                print(f"   已完成: {stats['completed_orders']}个")
                print(f"   收入: {stats['revenue']}元")
                print(f"   目标: {stats['paid_orders']}/{stats['target']} ({stats['target_achievement']}%)")
                
            elif mode == "weekly":
                stats = service.get_weekly_stats()
                print(f"📈 每周统计 ({stats['period']})")
                print(f"   总订单: {stats['total_orders']}个")
                print(f"   唯一客户: {stats['unique_customers']}位")
                print(f"   已支付: {stats['paid_orders']}个")
                print(f"   总收入: {stats['total_revenue']}元")
                print(f"   周目标: {stats['total_revenue']}/{stats['weekly_target']}元 ({stats['target_achievement']}%)")
                
            else:
                print("使用方法: stats [daily|weekly]")
                
        elif command == "config":
            config = service.config
            print("⚙️ 系统配置:")
            print(f"   定价: {config['pricing']}")
            print(f"   折扣: 首单{config['discounts']['first_order']*10}折, 前3位额外{config['discounts']['first_three']*10}折")
            print(f"   交付时间: {config['delivery_time']}小时")
            print(f"   免费修改: {config['free_modifications']}次")
            print(f"   每日目标: {config['daily_target']}单")
            print(f"   每周目标: {config['weekly_target']}元")
            
        elif command == "cleanup":
            removed = service.cleanup_test_orders()
            if removed > 0:
                print(f"✅ 已清理 {removed} 个测试订单")
            else:
                print("✅ 没有测试订单需要清理")
                
        else:
            print(f"未知命令: {command}")
            print_help()
            
    except Exception as e:
        print(f"❌ 执行出错: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()