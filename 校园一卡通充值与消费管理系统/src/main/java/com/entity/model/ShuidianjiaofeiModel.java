package com.entity.model;

import com.entity.ShuidianjiaofeiEntity;

import com.baomidou.mybatisplus.annotations.TableName;
import java.util.Date;
import org.springframework.format.annotation.DateTimeFormat;

import com.fasterxml.jackson.annotation.JsonFormat;
import java.io.Serializable;
 

/**
 * 水电缴费
 * 接收传参的实体类  
 *（实际开发中配合移动端接口开发手动去掉些没用的字段， 后端一般用entity就够用了） 
 * 取自ModelAndView 的model名称
 * 
 * @email 
 * @date 2025-04-14 15:56:53
 */
public class ShuidianjiaofeiModel  implements Serializable {
	private static final long serialVersionUID = 1L;

	 			
	/**
	 * 姓名
	 */
	
	private String xingming;
		
	/**
	 * 缴费单
	 */
	
	private String jiaofeidan;
		
	/**
	 * 缴费名称
	 */
	
	private String jiaofeimingcheng;
		
	/**
	 * 缴费类型
	 */
	
	private String jiaofeileixing;
		
	/**
	 * 单价
	 */
	
	private Double danjia;
		
	/**
	 * 用量
	 */
	
	private Double yongliang;
		
	/**
	 * 缴费金额
	 */
	
	private Double money;
		
	/**
	 * 录入日期
	 */
		
	@JsonFormat(locale="zh", timezone="GMT+8", pattern="yyyy-MM-dd HH:mm:ss")
	@DateTimeFormat 
	private Date lururiqi;
		
	/**
	 * 工作账号
	 */
	
	private String gongzuozhanghao;
		
	/**
	 * 工作姓名
	 */
	
	private String gongzuoxingming;
		
	/**
	 * 缴费状态
	 */
	
	private String jiaofeizhuangtai;
		
	/**
	 * 用户id
	 */
	
	private Long userid;
				
	
	/**
	 * 设置：姓名
	 */
	 
	public void setXingming(String xingming) {
		this.xingming = xingming;
	}
	
	/**
	 * 获取：姓名
	 */
	public String getXingming() {
		return xingming;
	}
				
	
	/**
	 * 设置：缴费单
	 */
	 
	public void setJiaofeidan(String jiaofeidan) {
		this.jiaofeidan = jiaofeidan;
	}
	
	/**
	 * 获取：缴费单
	 */
	public String getJiaofeidan() {
		return jiaofeidan;
	}
				
	
	/**
	 * 设置：缴费名称
	 */
	 
	public void setJiaofeimingcheng(String jiaofeimingcheng) {
		this.jiaofeimingcheng = jiaofeimingcheng;
	}
	
	/**
	 * 获取：缴费名称
	 */
	public String getJiaofeimingcheng() {
		return jiaofeimingcheng;
	}
				
	
	/**
	 * 设置：缴费类型
	 */
	 
	public void setJiaofeileixing(String jiaofeileixing) {
		this.jiaofeileixing = jiaofeileixing;
	}
	
	/**
	 * 获取：缴费类型
	 */
	public String getJiaofeileixing() {
		return jiaofeileixing;
	}
				
	
	/**
	 * 设置：单价
	 */
	 
	public void setDanjia(Double danjia) {
		this.danjia = danjia;
	}
	
	/**
	 * 获取：单价
	 */
	public Double getDanjia() {
		return danjia;
	}
				
	
	/**
	 * 设置：用量
	 */
	 
	public void setYongliang(Double yongliang) {
		this.yongliang = yongliang;
	}
	
	/**
	 * 获取：用量
	 */
	public Double getYongliang() {
		return yongliang;
	}
				
	
	/**
	 * 设置：缴费金额
	 */
	 
	public void setMoney(Double money) {
		this.money = money;
	}
	
	/**
	 * 获取：缴费金额
	 */
	public Double getMoney() {
		return money;
	}
				
	
	/**
	 * 设置：录入日期
	 */
	 
	public void setLururiqi(Date lururiqi) {
		this.lururiqi = lururiqi;
	}
	
	/**
	 * 获取：录入日期
	 */
	public Date getLururiqi() {
		return lururiqi;
	}
				
	
	/**
	 * 设置：工作账号
	 */
	 
	public void setGongzuozhanghao(String gongzuozhanghao) {
		this.gongzuozhanghao = gongzuozhanghao;
	}
	
	/**
	 * 获取：工作账号
	 */
	public String getGongzuozhanghao() {
		return gongzuozhanghao;
	}
				
	
	/**
	 * 设置：工作姓名
	 */
	 
	public void setGongzuoxingming(String gongzuoxingming) {
		this.gongzuoxingming = gongzuoxingming;
	}
	
	/**
	 * 获取：工作姓名
	 */
	public String getGongzuoxingming() {
		return gongzuoxingming;
	}
				
	
	/**
	 * 设置：缴费状态
	 */
	 
	public void setJiaofeizhuangtai(String jiaofeizhuangtai) {
		this.jiaofeizhuangtai = jiaofeizhuangtai;
	}
	
	/**
	 * 获取：缴费状态
	 */
	public String getJiaofeizhuangtai() {
		return jiaofeizhuangtai;
	}
				
	
	/**
	 * 设置：用户id
	 */
	 
	public void setUserid(Long userid) {
		this.userid = userid;
	}
	
	/**
	 * 获取：用户id
	 */
	public Long getUserid() {
		return userid;
	}
			
}
