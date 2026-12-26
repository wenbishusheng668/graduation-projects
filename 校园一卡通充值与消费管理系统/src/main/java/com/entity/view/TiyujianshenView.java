package com.entity.view;

import com.entity.TiyujianshenEntity;

import com.baomidou.mybatisplus.annotations.TableName;
import org.apache.commons.beanutils.BeanUtils;
import java.lang.reflect.InvocationTargetException;
import java.math.BigDecimal;

import java.io.Serializable;
import com.utils.EncryptUtil;
 

/**
 * 体育健身
 * 后端返回视图实体辅助类   
 * （通常后端关联的表或者自定义的字段需要返回使用）
 * 
 * @email 
 * @date 2025-04-14 15:56:53
 */
@TableName("tiyujianshen")
public class TiyujianshenView  extends TiyujianshenEntity implements Serializable {
	private static final long serialVersionUID = 1L;

	public TiyujianshenView(){
	}
 
 	public TiyujianshenView(TiyujianshenEntity tiyujianshenEntity){
 	try {
			BeanUtils.copyProperties(this, tiyujianshenEntity);
		} catch (IllegalAccessException | InvocationTargetException e) {
			// TODO Auto-generated catch block
			e.printStackTrace();
		}
 		
	}


}
