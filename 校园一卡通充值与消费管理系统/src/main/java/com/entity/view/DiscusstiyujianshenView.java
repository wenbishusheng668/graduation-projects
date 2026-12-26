package com.entity.view;

import com.entity.DiscusstiyujianshenEntity;

import com.baomidou.mybatisplus.annotations.TableName;
import org.apache.commons.beanutils.BeanUtils;
import java.lang.reflect.InvocationTargetException;
import java.math.BigDecimal;

import java.io.Serializable;
import com.utils.EncryptUtil;
 

/**
 * 体育健身评论表
 * 后端返回视图实体辅助类   
 * （通常后端关联的表或者自定义的字段需要返回使用）
 * 
 * @email 
 * @date 2025-04-14 15:56:54
 */
@TableName("discusstiyujianshen")
public class DiscusstiyujianshenView  extends DiscusstiyujianshenEntity implements Serializable {
	private static final long serialVersionUID = 1L;

	public DiscusstiyujianshenView(){
	}
 
 	public DiscusstiyujianshenView(DiscusstiyujianshenEntity discusstiyujianshenEntity){
 	try {
			BeanUtils.copyProperties(this, discusstiyujianshenEntity);
		} catch (IllegalAccessException | InvocationTargetException e) {
			// TODO Auto-generated catch block
			e.printStackTrace();
		}
 		
	}


}
