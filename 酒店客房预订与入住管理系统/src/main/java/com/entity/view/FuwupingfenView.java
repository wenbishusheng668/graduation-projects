package com.entity.view;

import com.entity.FuwupingfenEntity;

import com.baomidou.mybatisplus.annotations.TableName;
import org.apache.commons.beanutils.BeanUtils;
import java.lang.reflect.InvocationTargetException;
import java.math.BigDecimal;

import java.io.Serializable;
import com.utils.EncryptUtil;
 

/**
 * 服务评分
 * 后端返回视图实体辅助类   
 * （通常后端关联的表或者自定义的字段需要返回使用）
 * 
 * @email 
 * @date 2025-02-25 17:29:11
 */
@TableName("fuwupingfen")
public class FuwupingfenView  extends FuwupingfenEntity implements Serializable {
	private static final long serialVersionUID = 1L;

	public FuwupingfenView(){
	}
 
 	public FuwupingfenView(FuwupingfenEntity fuwupingfenEntity){
 	try {
			BeanUtils.copyProperties(this, fuwupingfenEntity);
		} catch (IllegalAccessException | InvocationTargetException e) {
			// TODO Auto-generated catch block
			e.printStackTrace();
		}
 		
	}


}
