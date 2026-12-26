package com.entity.view;

import com.entity.YuyuexiangmuEntity;

import com.baomidou.mybatisplus.annotations.TableName;
import org.apache.commons.beanutils.BeanUtils;
import java.lang.reflect.InvocationTargetException;
import java.math.BigDecimal;

import java.io.Serializable;
import com.utils.EncryptUtil;
 

/**
 * 预约项目
 * 后端返回视图实体辅助类   
 * （通常后端关联的表或者自定义的字段需要返回使用）
 * 
 * @email 
 * @date 2025-04-14 15:56:53
 */
@TableName("yuyuexiangmu")
public class YuyuexiangmuView  extends YuyuexiangmuEntity implements Serializable {
	private static final long serialVersionUID = 1L;

	public YuyuexiangmuView(){
	}
 
 	public YuyuexiangmuView(YuyuexiangmuEntity yuyuexiangmuEntity){
 	try {
			BeanUtils.copyProperties(this, yuyuexiangmuEntity);
		} catch (IllegalAccessException | InvocationTargetException e) {
			// TODO Auto-generated catch block
			e.printStackTrace();
		}
 		
	}


}
